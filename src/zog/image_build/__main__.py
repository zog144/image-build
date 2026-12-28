import argparse
import json
from pathlib import Path
from . import ImageBuild, read_selection
from .metadata import literal


def main():
    parser = argparse.ArgumentParser(description="Build source-only Zog images")
    parser.add_argument("--package-dir", type=Path, required=True)
    parser.add_argument("--state-dir", type=Path, required=True)
    parser.add_argument("--controller-config", type=Path)
    parser.add_argument("--provenance-config", type=Path, help="explicit destination/source Build Record configuration")
    parser.add_argument("--compiler-adoption", type=Path, help="source-review adoption configuration; not protected execution authority")
    parser.add_argument("--protected-adoption-selection",type=Path,help="independently selected protected current.json (installer/launcher contract)")
    parser.add_argument("--integrity-policy",choices=("full","development","development-final-sha256"),default="full")
    parser.add_argument("--compilation-environment",choices=("shared","isolated"),default="isolated")
    parser.add_argument("--fresh-verification",action="store_true")
    parser.add_argument("--extend-compiler",action="store_true",help="explicitly retain selected adopted compiler and add new runtime packages")
    parser.add_argument("--dependency-diagnostics", action=__import__("argparse").BooleanOptionalAction, default=None)
    parser.add_argument("--source-mirror-config", type=Path)
    sub = parser.add_subparsers(dest="operation", required=True)
    host = sub.add_parser("import-bootstrap")
    host.add_argument("root", type=Path)
    host.add_argument("provenance", type=Path)
    bootstrap = sub.add_parser("bootstrap")
    bootstrap.add_argument("host_generation", type=Path)
    bootstrap.add_argument("stages", type=Path)
    build = sub.add_parser("build")
    build.add_argument("toolchain_generation", type=Path)
    build.add_argument("targets", nargs="+")
    build.add_argument("--shared-open-plan",type=Path)
    plan = sub.add_parser("plan-shared")
    plan.add_argument("toolchain_generation",type=Path)
    plan.add_argument("targets",nargs="+")
    check = sub.add_parser("verify-seed")
    check.add_argument("host_generation", type=Path)
    check.add_argument("targets", nargs="+")
    for name in ("resume", "inspect", "release"):
        command = sub.add_parser(name)
        command.add_argument("pipeline_id")
    from .portable_cli import add_commands, dispatch, OPERATIONS
    add_commands(sub)
    args = parser.parse_args()
    authority = None
    if args.protected_adoption_selection is not None:
        if args.compiler_adoption is not None or args.provenance_config is None or args.controller_config is None:
            parser.error("protected adoption requires provenance and controller configs, without --compiler-adoption")
        from .portable_authority import CurrentSelection
        authority = CurrentSelection(args.protected_adoption_selection,state=args.state_dir,
                    package_dir=args.package_dir,provenance_path=args.provenance_config,
                    controller_path=args.controller_config)
        authority.recheck(phase="pending" if args.operation in ("generation-adopt","generation-reapprove") else "current")
    if args.compiler_adoption is not None and args.operation in ("build","plan-shared","resume"):
        parser.error("adopted execution/planning requires --protected-adoption-selection and independently reviewed launcher")
    runner = None
    retirement = (args.operation == "generation-retire" and args.published or
                  args.operation == "generation-retention" and args.keep is not None)
    if (retirement and args.controller_config is not None or
            args.operation not in ("import-bootstrap", "inspect", "plan-shared") and args.operation not in OPERATIONS):
        if args.controller_config is None:
            parser.error("--controller-config is required for execution and release")
        from .configuration import configured_runner
        runner = configured_runner(args.controller_config, args.state_dir)
    source_mirror = None
    if args.source_mirror_config is not None:
        from .archive_mirror import configured_source_mirror
        source_mirror = configured_source_mirror(args.source_mirror_config)
    provenance = None
    if args.provenance_config is not None:
        from .provenance import Provenance
        from .portable_generation import _json, _read, MAX_ENVELOPE
        provenance = Provenance.from_configuration(args.state_dir, authority.provenance if authority else _json(_read(args.provenance_config, MAX_ENVELOPE)))
    compiler_adoption = authority.snapshot['selection'] if authority else None
    if args.compiler_adoption is not None:
        from .portable_generation import _json, _read, MAX_ENVELOPE
        compiler_adoption = _json(_read(args.compiler_adoption, MAX_ENVELOPE))
    builder = ImageBuild(
        package_dir=args.package_dir,
        state_dir=args.state_dir,
        runner=runner,
        source_mirror=source_mirror,
        integrity_policy=args.integrity_policy,
        compilation_environment=args.compilation_environment,
        fresh_verification=args.fresh_verification,
        dependency_diagnostics=args.dependency_diagnostics,
        provenance=provenance,
        compiler_adoption=compiler_adoption,
        adoption_authority=authority,
        extend_compiler=args.extend_compiler,
    )
    if args.operation in OPERATIONS:
        dispatch(builder,args)
        return
    if args.operation == "plan-shared":
        print(json.dumps(builder.plan_shared_open(args.targets,toolchain=builder._select(args.toolchain_generation)),indent=2))
        return
    if args.operation == "inspect":
        print(json.dumps(builder.inspect_pipeline(args.pipeline_id), indent=2))
        return
    if args.operation == "release":
        print(json.dumps(builder.release_pipeline(args.pipeline_id), indent=2))
        return
    if args.operation == "import-bootstrap":
        result = builder.import_bootstrap(
            args.root, json.loads(args.provenance.read_text())
        )
    elif args.operation == "bootstrap":
        result = builder.bootstrap(
            builder._select(args.host_generation), literal(args.stages)
        )
    elif args.operation == "verify-seed":
        result = builder.verify_seed(args.targets, host_bootstrap=builder._select(args.host_generation))
    elif args.operation == "resume":
        result = builder.resume(args.pipeline_id)
    else:
        result = builder.ensure(
            args.targets, toolchain=builder._select(args.toolchain_generation),
            **({"shared_open_plan":json.loads(args.shared_open_plan.read_text())} if args.shared_open_plan else {})
        )
    print(
        json.dumps(
            {
                "generation": result.generation,
                "root": str(result.root.resolve()),
                "reused": result.reused,
            }
        )
    )


if __name__ == "__main__":
    main()
