"""Producer-side read-only protected current-selection contract (review candidate).

Host-install/Host-deploy own publication, current installation readback,
invalidation and the external writer fence. This consumer checks exact bytes
and local boot/custody, but cannot attest the active runtime from a JSON file.
Only the independently selected canonical current.json path may be supplied
by the reviewed launcher. No selector creation, grant or privileged action.
"""
import hashlib
import os
import platform
import stat
from pathlib import Path

from .errors import ImageBuildError
from .portable_generation import _hex, _json, MAX_ENVELOPE
from .portable_adoption import _approval

KIND="zog-compiler-adoption-current-v1"


def _fail(message):
    raise ImageBuildError("protected compiler adoption: "+message)


def _trusted(info,directory):
    if (info.st_uid!=0 or info.st_mode & 0o022
            or not (stat.S_ISDIR(info.st_mode) if directory else stat.S_ISREG(info.st_mode))
            or (not directory and info.st_nlink!=1)):
        _fail("writable or untrusted authority custody")


def protected_bytes(path,maximum=MAX_ENVELOPE):
    """Descriptor walk, no links; verify exact named file after bounded read."""
    path=Path(path)
    if not path.is_absolute() or path.resolve()!=path or path==Path("/"):
        _fail("authority path must be canonical absolute")
    # Linux O_PATH acquires a directory identity without requiring directory
    # enumeration permission. Each relative open still requires search access;
    # the evidence leaf must be readable as before.
    directory_flags=os.O_PATH|os.O_DIRECTORY|os.O_NOFOLLOW
    fd=os.open("/",directory_flags)
    try:
        _trusted(os.fstat(fd),True)
        for part in path.parts[1:-1]:
            nxt=os.open(part,directory_flags,dir_fd=fd)
            os.close(fd)
            fd=nxt
            _trusted(os.fstat(fd),True)
        leaf=os.open(path.name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=fd)
        with os.fdopen(leaf,"rb") as stream:
            before=os.fstat(stream.fileno())
            _trusted(before,False)
            if before.st_size>maximum:
                _fail("authority record exceeds bound")
            raw=stream.read(maximum+1)
            after=os.fstat(stream.fileno())
            named=os.stat(path.name,dir_fd=fd,follow_symlinks=False)
            def stamp(st):
                return (st.st_dev,st.st_ino,st.st_mode,st.st_uid,st.st_gid,
                        st.st_nlink,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
            if len(raw)!=before.st_size or stamp(before)!=stamp(after) or stamp(after)!=stamp(named):
                _fail("authority record changed during read")
            return raw
    finally:
        os.close(fd)


def _bound(ref,maximum=MAX_ENVELOPE):
    if not isinstance(ref,dict) or set(ref)!={"path","sha256"}:
        _fail("protected file reference differs")
    raw=protected_bytes(ref["path"],maximum)
    if hashlib.sha256(raw).hexdigest()!=_hex(ref["sha256"]):
        _fail("protected file digest differs")
    return _json(raw)


def _boot():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


class CurrentSelection:
    """Snapshot selected by independent owner, with repeated readback.

    The external custodian must invalidate it before service/runtime changes
    and maintain the admission fence. A static record is not a live verifier.
    """
    def __init__(self,path,*,state,package_dir,provenance_path,controller_path):
        self.path=Path(path)
        if self.path.name!="current.json":
            _fail("select the protected current.json, not historical approval")
        self.state=str(Path(state).resolve())
        self.package_dir=str(Path(package_dir).resolve())
        self.provenance_path=str(Path(provenance_path).absolute()) if provenance_path is not None else None
        self.controller_path=str(Path(controller_path).absolute()) if controller_path is not None else None
        self.snapshot,self.approval,self.provenance,self.controller=self._observe()

    def _observe(self):
        value=_json(protected_bytes(self.path))
        keys={"schema","kind","phase","boot_id","state_path","package_dir","selection",
              "approval","provenance_config","controller_config","installation"}
        if (not isinstance(value,dict) or set(value)!=keys or type(value["schema"]) is not int
                or value["schema"]!=1 or value["kind"]!=KIND
                or value["phase"] not in ("pending","current")
                or value["boot_id"]!=_boot() or value["state_path"]!=self.state
                or value["package_dir"]!=self.package_dir):
            _fail("current selector missing, stale or wrong Project")
        from .portable_adoption import configured
        selection=configured(value["selection"])
        if (value["provenance_config"]["path"]!=self.provenance_path
                or value["controller_config"]["path"]!=self.controller_path):
            _fail("independent configuration paths differ")
        provenance=_bound(value["provenance_config"])
        controller=_bound(value["controller_config"])
        approval=_bound(value["approval"])
        subject=_approval(approval,selection["approval_id"])
        if (subject["generation"]!=selection["generation"]
                or subject["installation"]!=value["installation"]
                or subject["destination_scope"]!=[provenance["host_id"],provenance["project_id"]]
                or subject["backing"]["state"]["path"]!=self.state
                or subject["backing"]["project"]["path"]!=str(Path(self.state).parent)
                or controller["project_root"]!=str(Path(self.state).parent)
                or subject["destination_owner"]!=[os.geteuid(),os.getegid()]
                or any(row["boot_id"]!=value["boot_id"] for row in subject["backing"].values())):
            _fail("current selector approval or execution identity differs")
        descriptor=value["installation"]
        summary=_bound(dict(path=descriptor["evidence_path"],sha256=descriptor["evidence_sha256"]),1024*1024)
        summary_keys={"schema","kind","host_id","installation_id","project_id","purpose","observed_at",
                      "boot_id","architecture","selection_sha256","owner_selection","installation_record",
                      "backing","reports","result","execution_authorized","grant_authorized","native_compiler_accepted"}
        if (set(summary)!=summary_keys or type(summary["schema"]) is not int
                or type(summary["observed_at"]) is not int or summary["observed_at"]<0
                or summary["architecture"]!=platform.machine()):
            _fail("current installation summary schema or architecture differs")
        _hex(summary["selection_sha256"])
        record=summary["installation_record"]
        record_keys={"path","sha256","record_id","host_identity_reference",
                     "host_public_fingerprint","state_identity_reference"}
        # Host-install's identity and local_installation observers add one
        # explicit binding field. Keep the legacy reference schema as well;
        # the complete summary bytes remain bound to the approved descriptor.
        if (not isinstance(record,dict) or
                set(record) not in (record_keys,record_keys|{"fresh_identity_binding_sha256"})):
            _fail("installation record reference differs")
        _hex(record["sha256"])
        if not isinstance(record["path"],str) or not Path(record["path"]).is_absolute():
            _fail("installation record path differs")
        if any(not isinstance(record[k],str) or not record[k].strip()
               for k in ("record_id","state_identity_reference")):
            _fail("installation record identity differs")
        host_ref=record["host_identity_reference"]
        fingerprint=record["host_public_fingerprint"]
        binding=record.get("fresh_identity_binding_sha256")
        if host_ref is None or fingerprint is None:
            # Local installation custody does not assert a Host identity.
            if host_ref is not None or fingerprint is not None or binding is not None:
                _fail("installation record identity binding differs")
        else:
            if any(not isinstance(v,str) or not v.strip() for v in (host_ref,fingerprint)):
                _fail("installation record identity binding differs")
            # The independently invoked Host-install verifier, not this
            # read-only consumer, attests the actual identity binding.
            if binding is not None:
                _hex(binding)
        for ref in summary["reports"].values():
            if (set(ref)!={"path","sha256","size"} or not isinstance(ref["path"],str)
                    or not Path(ref["path"]).is_absolute() or type(ref["size"]) is not int or ref["size"]<1):
                _fail("installation report reference differs")
            _hex(ref["sha256"])
        # Host-install issue #74 proposed summary. Full report verification
        # and actual live installation freshness remain external duties.
        owner=summary.get("owner_selection",{})
        if (set(owner)!={"project_path","project_owner","state_path","state_backing","controller_peer"}
                or set(owner["state_backing"])!={"backend","filesystem_uuid","partition_uuid",
                                                 "device_identity","mount_path","mount_root"}
                or owner["state_backing"]["backend"] not in ("dedicated-filesystem","root-directory")):
            _fail("installation owner selection schema differs")
        if (summary.get("schema")!=1
                or summary.get("kind")!="zog-compiler-destination-installation-evidence-v1"
                or summary.get("result")!="observed-matches-selected-installation"
                or summary.get("host_id")!=provenance["host_id"]
                or summary.get("project_id")!=provenance["project_id"]
                or summary.get("installation_id")!=descriptor["identity"]
                or summary.get("purpose")!="ordinary-compiler-input"
                or summary.get("boot_id")!=value["boot_id"]
                or any(summary.get(k) is not False for k in
                       ("execution_authorized","grant_authorized","native_compiler_accepted"))
                or owner.get("project_path")!=str(Path(self.state).parent)
                or owner.get("state_path")!=self.state
                or owner.get("project_owner")!=subject["destination_owner"]
                or owner.get("controller_peer")!=subject["controller_peer"]
                or summary.get("backing")!={k:subject["backing"][k] for k in ("project","state")}
                or set(summary.get("reports",{}))!={"accounts","storage","runtime","services","journal","identity","fence"}):
            _fail("current installation summary binding differs")
        return value,approval,provenance,controller

    def recheck(self,*,phase,approval=None,approval_id=None):
        value,observed,provenance,controller=self._observe()
        if (value!=self.snapshot or observed!=self.approval or provenance!=self.provenance
                or controller!=self.controller or value["phase"]!=phase):
            _fail("current protected selection changed or wrong phase")
        if approval is not None and (approval!=observed or approval_id!=value["selection"]["approval_id"]):
            _fail("approval differs from protected current selection")
        return value["selection"]

    def check_admission(self,receipt,subject):
        self.recheck(phase="current",approval=receipt["approval"],approval_id=receipt["approval_id"])
        if subject!=self.approval["subject"]:
            _fail("current protected adoption subject differs")
