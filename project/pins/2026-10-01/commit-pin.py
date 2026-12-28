# Data only; parsed with ast.literal_eval.
{
  "schema": 1,
  "date": "2026-10-01",
  "recorded_on": "2026-10-02",
  "policy": "Monthly reviewed source pins. No moving master resolution during normal builds.",
  "review_status": "Reviewed public-source correction: preserve all 139 retained stage recipe keys, bind five changed public recipe source sets, and add seven catalogue-only graphical source plans without executable stage recipes. Additive graphical source reconciliation 2026-12-28: retain prior source identities and recipe mappings; add 36 reviewed stage source lists from PR57 for this same October version; native build acceptance pending.",
  "packages": {
    "acl": {
      "version": "2.4.0",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://download.savannah.gnu.org/releases/acl/acl-2.4.0.tar.xz",
        "sha256": "e661131456d2708a01c614a0f400e11d7d1bfaeb6f3e74b75bb980b72f0161a3",
      },
      "upstream_revision": None,
      "status": "lfs-release-pin; build-acceptance-pending",
      "recipes": {
        "acl/stages/final": [
          {
            "url": "https://download.savannah.gnu.org/releases/acl/acl-2.4.0.tar.xz",
            "sha256": "e661131456d2708a01c614a0f400e11d7d1bfaeb6f3e74b75bb980b72f0161a3",
            "destination": "upstream",
            "archive": True,
          },
        ],
        "acl/stages/test-bootstrap": [
          {
            "url": "https://download.savannah.gnu.org/releases/acl/acl-2.4.0.tar.xz",
            "sha256": "e661131456d2708a01c614a0f400e11d7d1bfaeb6f3e74b75bb980b72f0161a3",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "agreety": {
      "version": "0.10.3",
      "source": {
        "url": "https://deb.debian.org/debian/pool/main/g/greetd/greetd_0.10.3.orig.tar.gz",
        "sha256": "ee5cb70e0add4ca9c9fe57e47581ab0002d44c07743fb5492469f3b570db640b",
      },
      "upstream_revision": None,
      "status": "catalogue-only-source-pin; cargo-source-closure-frozen",
      "license_scope": "GPL-3.0; exact Cargo sources frozen; per-crate license review pending",
      "recorded_on": "2026-10-20",
      "recipes": {},
    },
    "attr": {
      "version": "2.6.0",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://download.savannah.gnu.org/releases/attr/attr-2.6.0.tar.gz",
        "sha256": "d42fa374513180bb48cb11a46696f488240e5124ff1e6ad88b0abff706985612",
      },
      "upstream_revision": None,
      "status": "lfs-release-pin; build-acceptance-pending",
      "recipes": {
        "attr/stages/final": [
          {
            "url": "https://download.savannah.gnu.org/releases/attr/attr-2.6.0.tar.gz",
            "sha256": "d42fa374513180bb48cb11a46696f488240e5124ff1e6ad88b0abff706985612",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "bash": {
      "version": "5.3",
      "source": {
        "url": "https://ftpmirror.gnu.org/bash/bash-5.3.tar.gz",
        "sha256": "0d5cd86965f869a26cf64f4b71be7b96f90a3ba8b3d74e27e8e9d9d5550f31ba",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "bash/stages/temporary": [
          {
            "url": "https://ftpmirror.gnu.org/bash/bash-5.3.tar.gz",
            "sha256": "0d5cd86965f869a26cf64f4b71be7b96f90a3ba8b3d74e27e8e9d9d5550f31ba",
            "destination": "upstream",
            "archive": True,
          },
        ],
        "bash/stages/temporary-cwd": [
          {
            "url": "https://ftpmirror.gnu.org/bash/bash-5.3.tar.gz",
            "sha256": "0d5cd86965f869a26cf64f4b71be7b96f90a3ba8b3d74e27e8e9d9d5550f31ba",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "bc": {
      "version": "7.0.3",
      "source": {
        "url": "https://github.com/gavinhoward/bc/releases/download/7.0.3/bc-7.0.3.tar.xz",
        "sha256": "91eb74caed0ee6655b669711a4f350c25579778694df248e28363318e03c7fc4",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "bc/stages/final": [
          {
            "url": "https://github.com/gavinhoward/bc/releases/download/7.0.3/bc-7.0.3.tar.xz",
            "sha256": "91eb74caed0ee6655b669711a4f350c25579778694df248e28363318e03c7fc4",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "binutils": {
      "version": "2.47",
      "source": {
        "url": "https://sourceware.org/pub/binutils/releases/binutils-2.47.tar.xz",
        "sha256": "154ab23b60070e8f27013c22977f1129425d67d1e8acd6e13010e617811e4cff",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "binutils/stages/cross-initial": [
          {
            "url": "https://sourceware.org/pub/binutils/releases/binutils-2.47.tar.xz",
            "sha256": "154ab23b60070e8f27013c22977f1129425d67d1e8acd6e13010e617811e4cff",
            "destination": "upstream",
            "archive": True,
          },
        ],
        "binutils/stages/final": [
          {
            "url": "https://sourceware.org/pub/binutils/releases/binutils-2.47.tar.xz",
            "sha256": "154ab23b60070e8f27013c22977f1129425d67d1e8acd6e13010e617811e4cff",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://sourceware.org/git/?p=binutils-gdb.git;a=patch;h=2d570d754422b4990f590829c4bed905a327bc7b",
            "sha256": "cc4aaa5749b3b6cb3d5296ec1485c667c8e438dbd32b1530025e19cf95896060",
            "destination": "patches/gprofng-34502.patch",
            "archive": False,
          },
        ],
        "binutils/stages/native-temporary": [
          {
            "url": "https://sourceware.org/pub/binutils/releases/binutils-2.47.tar.xz",
            "sha256": "154ab23b60070e8f27013c22977f1129425d67d1e8acd6e13010e617811e4cff",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "bison": {
      "version": "3.8.2",
      "source": {
        "url": "https://ftp.gnu.org/gnu/bison/bison-3.8.2.tar.xz",
        "sha256": "9bba0214ccf7f1079c5d59210045227bcf619519840ebfa80cd3849cff5a5bf2",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "bison/stages/native-environment": [
          {
            "url": "https://ftp.gnu.org/gnu/bison/bison-3.8.2.tar.xz",
            "sha256": "9bba0214ccf7f1079c5d59210045227bcf619519840ebfa80cd3849cff5a5bf2",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "build-environment": {
      "version": "1",
      "status": "reviewed-original-fixture; corrected-license-material-closure",
      "recorded_on": "2026-10-20",
      "recipes": {
        "build-environment/stages/systemd-test": [
          {
            "url": "recipe:fixtures/os-release",
            "sha256": "ce0505b3a16e37d668bed01967e37eb3b90aadee9864201bf890520e627c048d",
            "destination": "inputs/os-release",
            "archive": False,
          },
          {
            "url": "recipe:fixtures/COPYRIGHT",
            "sha256": "153d80eda53b3b4f4d83026a05857903946096f9d742d40b751c2a22ca06bfe7",
            "destination": "inputs/COPYRIGHT",
            "archive": False,
          },
          {
            "url": "recipe:fixtures/LICENSES/BSD-3-Clause.txt",
            "sha256": "12b85fc1f9cc9f1cade627244cd8e2aab2c61a9da3f2547b8326aa3388d7b6f0",
            "destination": "inputs/LICENSES/BSD-3-Clause.txt",
            "archive": False,
          },
          {
            "url": "recipe:fixtures/LICENSES/GPL-3.0-only.txt",
            "sha256": "fb981668c18a279e285fc4d83fba1e836cc84dd4daa73c9697d3cfd2d8aca6e0",
            "destination": "inputs/LICENSES/GPL-3.0-only.txt",
            "archive": False,
          },
        ],
      },
    },
    "bzip2": {
      "version": "1.0.8",
      "source": {
        "url": "https://www.sourceware.org/pub/bzip2/bzip2-1.0.8.tar.gz",
        "sha256": "ab5a03176ee106d3f0fa90e381da478ddae405918153cca248e682cd0c4a2269",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "bzip2/stages/final": [
          {
            "url": "https://www.sourceware.org/pub/bzip2/bzip2-1.0.8.tar.gz",
            "sha256": "ab5a03176ee106d3f0fa90e381da478ddae405918153cca248e682cd0c4a2269",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "ca-certificates": {
      "version": "2026-10-01",
      "source": {
        "url": "https://raw.githubusercontent.com/nss-dev/nss/8571d2bf95b5003535a7ecf6b1e27ef0102aaeeb/lib/ckfw/builtins/certdata.txt",
        "sha256": "beb7e6dfe6499926e52c075c27bcfbe4c957f8609c575b3860273ae2806f63eb",
      },
      "upstream_revision": "8571d2bf95b5003535a7ecf6b1e27ef0102aaeeb",
      "status": "reviewed-new-package-pin",
      "recipes": {
        "ca-certificates/stages/final": [
          {
            "url": "https://raw.githubusercontent.com/nss-dev/nss/8571d2bf95b5003535a7ecf6b1e27ef0102aaeeb/lib/ckfw/builtins/certdata.txt",
            "sha256": "beb7e6dfe6499926e52c075c27bcfbe4c957f8609c575b3860273ae2806f63eb",
            "destination": "certdata.txt",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/nss-dev/nss/8571d2bf95b5003535a7ecf6b1e27ef0102aaeeb/COPYING",
            "sha256": "a20c1a32d1f8102432360b42e932869f7c11c7cdbacf9cac554c422132af47f4",
            "destination": "NSS-COPYING",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/curl/curl/39ad9b0771708c5aff20663a7ef3704bc55510d7/scripts/mk-ca-bundle.pl",
            "sha256": "8e278f4982210b37e4f9a048bd6ed23df41e4a054085bd73f8242628f03d09ca",
            "destination": "mk-ca-bundle.pl",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/curl/curl/39ad9b0771708c5aff20663a7ef3704bc55510d7/COPYING",
            "sha256": "82f2f4427d6545ee5aaac4f0b80428da6cc8ba41c2cf5da3a03680ec327b9681",
            "destination": "CURL-COPYING",
            "archive": False,
          },
        ],
      },
    },
    "check": {
      "version": "0.15.2",
      "source": {
        "url": "https://github.com/libcheck/check/releases/download/0.15.2/check-0.15.2.tar.gz",
        "sha256": "a8de4e0bacfb4d76dd1c618ded263523b53b85d92a146d8835eb1a52932fa20a",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recipes": {
        "check/stages/final": [
          {
            "url": "https://github.com/libcheck/check/releases/download/0.15.2/check-0.15.2.tar.gz",
            "sha256": "a8de4e0bacfb4d76dd1c618ded263523b53b85d92a146d8835eb1a52932fa20a",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "cmake": {
      "version": "4.4.4",
      "source": {
        "url": "https://github.com/Kitware/CMake/releases/download/v4.4.4/cmake-4.4.4.tar.gz",
        "sha256": "bd24c30d80a7744ae84b845ff080cc8453b06c622ef01066564108e9cefc44cf",
      },
      "upstream_revision": None,
      "status": "reviewed-release-added-2026-10-05; monthly-pin-no-moving-resolution",
      "recipes": {
        "cmake/stages/final": [
          {
            "url": "https://github.com/Kitware/CMake/releases/download/v4.4.4/cmake-4.4.4.tar.gz",
            "sha256": "bd24c30d80a7744ae84b845ff080cc8453b06c622ef01066564108e9cefc44cf",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "coreutils": {
      "version": "9.11",
      "source": {
        "url": "https://ftp.gnu.org/gnu/coreutils/coreutils-9.11.tar.xz",
        "sha256": "394024eda0a5955217ceda9cd1201e65dc8fa3aa29c2951135a49521d57c3cc3",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "coreutils/stages/temporary": [
          {
            "url": "https://ftp.gnu.org/gnu/coreutils/coreutils-9.11.tar.xz",
            "sha256": "394024eda0a5955217ceda9cd1201e65dc8fa3aa29c2951135a49521d57c3cc3",
            "destination": "upstream",
            "archive": True,
          },
        ],
        "coreutils/stages/acl-test-tools": [
          {
            "url": "https://ftp.gnu.org/gnu/coreutils/coreutils-9.11.tar.xz",
            "sha256": "394024eda0a5955217ceda9cd1201e65dc8fa3aa29c2951135a49521d57c3cc3",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "curl": {
      "version": "8.22.0",
      "source": {
        "url": "https://curl.se/download/curl-8.22.0.tar.xz",
        "sha256": "f7ef3ae8a22e521f289803fe93543eb64c329b58aa73a9e224dfd915a2a5f4f7",
      },
      "upstream_revision": None,
      "status": "reviewed-release-added-2026-10-05; monthly-pin-no-moving-resolution",
      "recipes": {
        "curl/stages/final": [
          {
            "url": "https://curl.se/download/curl-8.22.0.tar.xz",
            "sha256": "f7ef3ae8a22e521f289803fe93543eb64c329b58aa73a9e224dfd915a2a5f4f7",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "dbus": {
      "version": "1.16.2",
      "source": {
        "url": "https://dbus.freedesktop.org/releases/dbus/dbus-1.16.2.tar.xz",
        "sha256": "0ba2a1a4b16afe7bceb2c07e9ce99a8c2c3508e5dec290dbb643384bd6beb7e2",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-09",
      "recipes": {
        "dbus/stages/final": [
          {
            "url": "https://dbus.freedesktop.org/releases/dbus/dbus-1.16.2.tar.xz",
            "sha256": "0ba2a1a4b16afe7bceb2c07e9ce99a8c2c3508e5dec290dbb643384bd6beb7e2",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "dejagnu": {
      "version": "1.6.3",
      "source": {
        "url": "https://ftp.gnu.org/gnu/dejagnu/dejagnu-1.6.3.tar.gz",
        "sha256": "87daefacd7958b4a69f88c6856dbd1634261963c414079d0c371f589cd66a2e3",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "dejagnu/stages/final": [
          {
            "url": "https://ftp.gnu.org/gnu/dejagnu/dejagnu-1.6.3.tar.gz",
            "sha256": "87daefacd7958b4a69f88c6856dbd1634261963c414079d0c371f589cd66a2e3",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "diffutils": {
      "version": "3.12",
      "source": {
        "url": "https://ftpmirror.gnu.org/diffutils/diffutils-3.12.tar.xz",
        "sha256": "7c8b7f9fc8609141fdea9cece85249d308624391ff61dedaf528fcb337727dfd",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "diffutils/stages/temporary": [
          {
            "url": "https://ftpmirror.gnu.org/diffutils/diffutils-3.12.tar.xz",
            "sha256": "7c8b7f9fc8609141fdea9cece85249d308624391ff61dedaf528fcb337727dfd",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "e2fsprogs": {
      "version": "1.47.4",
      "source": {
        "url": "https://www.kernel.org/pub/linux/kernel/people/tytso/e2fsprogs/v1.47.4/e2fsprogs-1.47.4.tar.gz",
        "sha256": "da274408bebbfd13a5a2fc3cfc66e3ffff17c48534673aa67f88d49b99123b96",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-09",
      "recipes": {
        "e2fsprogs/stages/final": [
          {
            "url": "https://www.kernel.org/pub/linux/kernel/people/tytso/e2fsprogs/v1.47.4/e2fsprogs-1.47.4.tar.gz",
            "sha256": "da274408bebbfd13a5a2fc3cfc66e3ffff17c48534673aa67f88d49b99123b96",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "expat": {
      "version": "2.8.3",
      "source": {
        "url": "https://github.com/libexpat/libexpat/releases/download/R_2_8_3/expat-2.8.3.tar.xz",
        "sha256": "f6256df90c906773d344da084402b7d3e4f22ed41b1a59c989098a83d3ea0c85",
      },
      "upstream_revision": None,
      "status": "reviewed-release-pin; master-refresh-deferred",
      "recipes": {
        "expat/stages/final": [
          {
            "url": "https://github.com/libexpat/libexpat/releases/download/R_2_8_3/expat-2.8.3.tar.xz",
            "sha256": "f6256df90c906773d344da084402b7d3e4f22ed41b1a59c989098a83d3ea0c85",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "expect": {
      "version": "5.45.4",
      "source": {
        "url": "https://prdownloads.sourceforge.net/expect/expect5.45.4.tar.gz",
        "sha256": "49a7da83b0bdd9f46d04a04deec19c7767bb9a323e40c4781f89caf760b92c34",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "expect/stages/final": [
          {
            "url": "https://prdownloads.sourceforge.net/expect/expect5.45.4.tar.gz",
            "sha256": "49a7da83b0bdd9f46d04a04deec19c7767bb9a323e40c4781f89caf760b92c34",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://www.linuxfromscratch.org/patches/lfs/13.1/expect-5.45.4-gcc15-1.patch",
            "sha256": "ab5fc0af9e2e0f80d7623c1a3a3dbeb1da3d8c9134276792199df401f9eb2cec",
            "destination": "gcc15.patch",
            "archive": False,
          },
        ],
      },
    },
    "file": {
      "version": "5.48",
      "source": {
        "url": "https://astron.com/pub/file/file-5.48.tar.gz",
        "sha256": "ed14656883b23a364b4057c05595d93252da9bc473d30106519519d0da141283",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "file/stages/temporary": [
          {
            "url": "https://astron.com/pub/file/file-5.48.tar.gz",
            "sha256": "ed14656883b23a364b4057c05595d93252da9bc473d30106519519d0da141283",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "findutils": {
      "version": "4.11.0",
      "source": {
        "url": "https://ftp.gnu.org/gnu/findutils/findutils-4.11.0.tar.xz",
        "sha256": "bfd19cb06cc71f3352d567e90284d8cdac02ac89774bbeadf0b533b0c11432fd",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "findutils/stages/temporary": [
          {
            "url": "https://ftp.gnu.org/gnu/findutils/findutils-4.11.0.tar.xz",
            "sha256": "bfd19cb06cc71f3352d567e90284d8cdac02ac89774bbeadf0b533b0c11432fd",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "firefox-esr": {
      "version": "153.5.0esr",
      "source": {
        "url": "https://archive.mozilla.org/pub/firefox/releases/153.5.0esr/source/firefox-153.5.0esr.source.tar.xz",
        "sha256": "28714a7d4f9b38c7aafbe38022de7775a3d9cb3c1ebf19a567c26eb761e3410b",
      },
      "upstream_revision": None,
      "status": "catalogue-only-source-pin; source-pinned-application-plan",
      "license_scope": "MPL-2.0 primary with bundled third-party scopes; full source/license closure pending",
      "recorded_on": "2026-10-20",
      "recipes": {},
    },
    "flex": {
      "version": "2.6.4",
      "source": {
        "url": "https://github.com/westes/flex/releases/download/v2.6.4/flex-2.6.4.tar.gz",
        "sha256": "e87aae032bf07c26f85ac0ed3250998c37621d95f8bd748b31f15b33c45ee995",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "flex/stages/final": [
          {
            "url": "https://github.com/westes/flex/releases/download/v2.6.4/flex-2.6.4.tar.gz",
            "sha256": "e87aae032bf07c26f85ac0ed3250998c37621d95f8bd748b31f15b33c45ee995",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "fontconfig": {
      "version": "2.18.3",
      "source": {
        "url": "https://gitlab.freedesktop.org/api/v4/projects/890/packages/generic/fontconfig/2.18.3/fontconfig-2.18.3.tar.xz",
        "sha256": "4f7b554a38cdf78c033f666c8871f3749e14a094f65a07f630c91ed0b43d35e3",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recipes": {
        "fontconfig/stages/final": [
          {
            "url": "https://gitlab.freedesktop.org/api/v4/projects/890/packages/generic/fontconfig/2.18.3/fontconfig-2.18.3.tar.xz",
            "sha256": "4f7b554a38cdf78c033f666c8871f3749e14a094f65a07f630c91ed0b43d35e3",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "freetype": {
      "version": "2.14.3",
      "source": {
        "url": "https://downloads.sourceforge.net/freetype/freetype-2.14.3.tar.xz",
        "sha256": "36bc4f1cc413335368ee656c42afca65c5a3987e8768cc28cf11ba775e785a5f",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recipes": {
        "freetype/stages/final": [
          {
            "url": "https://downloads.sourceforge.net/freetype/freetype-2.14.3.tar.xz",
            "sha256": "36bc4f1cc413335368ee656c42afca65c5a3987e8768cc28cf11ba775e785a5f",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "gawk": {
      "version": "5.4.1",
      "source": {
        "url": "https://ftpmirror.gnu.org/gawk/gawk-5.4.1.tar.xz",
        "sha256": "07f6f7342b7febe4313fc2c2542ad93d64fe20ad8717200109f105a826f5fd37",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "gawk/stages/final": [
          {
            "url": "https://ftpmirror.gnu.org/gawk/gawk-5.4.1.tar.xz",
            "sha256": "07f6f7342b7febe4313fc2c2542ad93d64fe20ad8717200109f105a826f5fd37",
            "destination": "upstream",
            "archive": True,
          },
        ],
        "gawk/stages/temporary": [
          {
            "url": "https://ftpmirror.gnu.org/gawk/gawk-5.4.1.tar.xz",
            "sha256": "07f6f7342b7febe4313fc2c2542ad93d64fe20ad8717200109f105a826f5fd37",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "gcc": {
      "version": "16.2.0",
      "source": {
        "url": "https://ftp.gnu.org/gnu/gcc/gcc-16.2.0/gcc-16.2.0.tar.xz",
        "sha256": "e6738e29597f733270731aa90600f37ffdc045079dfc27ec7e8192cc81085c3e",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "gcc/stages/cross-initial": [
          {
            "url": "https://ftp.gnu.org/gnu/gcc/gcc-16.2.0/gcc-16.2.0.tar.xz",
            "sha256": "e6738e29597f733270731aa90600f37ffdc045079dfc27ec7e8192cc81085c3e",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://ftp.gnu.org/gnu/gmp/gmp-6.3.0.tar.xz",
            "sha256": "a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898",
            "destination": "gmp-source",
            "archive": True,
          },
          {
            "url": "https://ftp.gnu.org/gnu/mpfr/mpfr-4.2.2.tar.xz",
            "sha256": "b67ba0383ef7e8a8563734e2e889ef5ec3c3b898a01d00fa0a6869ad81c6ce01",
            "destination": "mpfr-source",
            "archive": True,
          },
          {
            "url": "https://ftp.gnu.org/gnu/mpc/mpc-1.4.1.tar.xz",
            "sha256": "91204cd32f164bd3b7c992d4a6a8ce6519511aadab30f78b6982d0bf8d73e931",
            "destination": "mpc-source",
            "archive": True,
          },
        ],
        "gcc/stages/final": [
          {
            "url": "https://ftp.gnu.org/gnu/gcc/gcc-15.3.0/gcc-15.3.0.tar.xz",
            "sha256": "fa59c1beef8995f27c4d71c1df227587189315d3e6faff1bb4306e61b0c530eb",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://raw.githubusercontent.com/zog144/zog/8aeb6ad76402a9f91d6408e445190b4c03dd69f8/third-party/gcc/patches/strchr-c23.patch",
            "sha256": "312cbc23d95b25d17141f2b90dec8a273b2eaacb21d2e0a8bc07f64d5b26baaf",
            "destination": "patches/strchr-c23.patch",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/zog144/zog/8aeb6ad76402a9f91d6408e445190b4c03dd69f8/third-party/gcc/patches/cpython-gcc15.patch",
            "sha256": "5b302894ccebee465679e8770b6e60de2356ead428674b4873aaa1081fe18031",
            "destination": "patches/cpython-gcc15.patch",
            "archive": False,
          },
        ],
        "gcc/stages/native-temporary": [
          {
            "url": "https://ftp.gnu.org/gnu/gcc/gcc-16.2.0/gcc-16.2.0.tar.xz",
            "sha256": "e6738e29597f733270731aa90600f37ffdc045079dfc27ec7e8192cc81085c3e",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://ftp.gnu.org/gnu/gmp/gmp-6.3.0.tar.xz",
            "sha256": "a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898",
            "destination": "gmp-source",
            "archive": True,
          },
          {
            "url": "https://ftp.gnu.org/gnu/mpfr/mpfr-4.2.2.tar.xz",
            "sha256": "b67ba0383ef7e8a8563734e2e889ef5ec3c3b898a01d00fa0a6869ad81c6ce01",
            "destination": "mpfr-source",
            "archive": True,
          },
          {
            "url": "https://ftp.gnu.org/gnu/mpc/mpc-1.4.1.tar.xz",
            "sha256": "91204cd32f164bd3b7c992d4a6a8ce6519511aadab30f78b6982d0bf8d73e931",
            "destination": "mpc-source",
            "archive": True,
          },
        ],
        "gcc/stages/temporary-libstdcpp": [
          {
            "url": "https://ftp.gnu.org/gnu/gcc/gcc-16.2.0/gcc-16.2.0.tar.xz",
            "sha256": "e6738e29597f733270731aa90600f37ffdc045079dfc27ec7e8192cc81085c3e",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
      "exceptions": {
        "gcc/stages/final": {
          "version": "15.3.0",
          "upstream_revision": "4db0e8df15bef836558857c291c323add11d035c",
          "reason": "PR121298 fallback; acceptance pending",
        },
      },
    },
    "gdbm": {
      "version": "1.26",
      "source": {
        "url": "https://ftp.gnu.org/gnu/gdbm/gdbm-1.26.tar.gz",
        "sha256": "6a24504a14de4a744103dcb936be976df6fbe88ccff26065e54c1c47946f4a5e",
      },
      "upstream_revision": None,
      "status": "reviewed-release-pin; master-refresh-deferred",
      "recipes": {
        "gdbm/stages/final": [
          {
            "url": "https://ftp.gnu.org/gnu/gdbm/gdbm-1.26.tar.gz",
            "sha256": "6a24504a14de4a744103dcb936be976df6fbe88ccff26065e54c1c47946f4a5e",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "gettext": {
      "version": "1.0",
      "source": {
        "url": "https://ftp.gnu.org/gnu/gettext/gettext-1.0.tar.xz",
        "sha256": "71132a3fb71e68245b8f2ac4e9e97137d3e5c02f415636eb508ae607bc01add7",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "gettext/stages/native-environment": [
          {
            "url": "https://ftp.gnu.org/gnu/gettext/gettext-1.0.tar.xz",
            "sha256": "71132a3fb71e68245b8f2ac4e9e97137d3e5c02f415636eb508ae607bc01add7",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "glibc": {
      "version": "2.44",
      "source": {
        "url": "https://ftp.gnu.org/gnu/glibc/glibc-2.44.tar.xz",
        "sha256": "37f600f2bef3c5e8300147059568b2a2e40a7ad6ccc65ce942556d49429cc667",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "glibc/stages/cross-initial": [
          {
            "url": "https://ftp.gnu.org/gnu/glibc/glibc-2.44.tar.xz",
            "sha256": "37f600f2bef3c5e8300147059568b2a2e40a7ad6ccc65ce942556d49429cc667",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://www.linuxfromscratch.org/patches/lfs/13.1/glibc-fhs-1.patch",
            "sha256": "643552db030e2f2d7ffde4f558e0f5f83d3fabf34a2e0e56ebdb49750ac27b0d",
            "destination": "patches/fhs.patch",
            "archive": False,
          },
          {
            "url": "https://www.linuxfromscratch.org/patches/lfs/13.1/glibc-2.44-upstream_fixes-1.patch",
            "sha256": "500567ff0a22e295bfe3b55e9b397796f71a19f01e1ff7fb29c9189482ee1809",
            "destination": "patches/upstream.patch",
            "archive": False,
          },
        ],
        "glibc/stages/final": [
          {
            "url": "https://ftp.gnu.org/gnu/glibc/glibc-2.44.tar.xz",
            "sha256": "37f600f2bef3c5e8300147059568b2a2e40a7ad6ccc65ce942556d49429cc667",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://www.linuxfromscratch.org/patches/lfs/13.1/glibc-fhs-1.patch",
            "sha256": "643552db030e2f2d7ffde4f558e0f5f83d3fabf34a2e0e56ebdb49750ac27b0d",
            "destination": "patches/fhs.patch",
            "archive": False,
          },
          {
            "url": "https://www.linuxfromscratch.org/patches/lfs/13.1/glibc-2.44-upstream_fixes-1.patch",
            "sha256": "500567ff0a22e295bfe3b55e9b397796f71a19f01e1ff7fb29c9189482ee1809",
            "destination": "patches/upstream.patch",
            "archive": False,
          },
        ],
      },
    },
    "gmp": {
      "version": "6.3.0",
      "source": {
        "url": "https://ftp.gnu.org/gnu/gmp/gmp-6.3.0.tar.xz",
        "sha256": "a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "gmp/stages/final": [
          {
            "archive": True,
            "destination": "upstream",
            "sha256": "a3c2b80201b89e68616f4ad30bc66aee4927c3ce50e33929ca819d5c43538898",
            "url": "https://ftp.gnu.org/gnu/gmp/gmp-6.3.0.tar.xz",
          },
        ],
      },
    },
    "gperf": {
      "version": "3.3",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://ftp.gnu.org/gnu/gperf/gperf-3.3.tar.gz",
        "sha256": "fd87e0aba7e43ae054837afd6cd4db03a3f2693deb3619085e6ed9d8d9604ad8",
      },
      "upstream_revision": None,
      "status": "new-reviewed-source-pin; acceptance-pending",
      "recipes": {
        "gperf/stages/final": [
          {
            "url": "https://ftp.gnu.org/gnu/gperf/gperf-3.3.tar.gz",
            "sha256": "fd87e0aba7e43ae054837afd6cd4db03a3f2693deb3619085e6ed9d8d9604ad8",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "greetd": {
      "version": "0.10.3",
      "source": {
        "url": "https://deb.debian.org/debian/pool/main/g/greetd/greetd_0.10.3.orig.tar.gz",
        "sha256": "ee5cb70e0add4ca9c9fe57e47581ab0002d44c07743fb5492469f3b570db640b",
      },
      "upstream_revision": None,
      "status": "catalogue-only-source-pin; cargo-source-closure-frozen",
      "license_scope": "GPL-3.0; exact Cargo sources frozen; per-crate license review pending",
      "recorded_on": "2026-10-20",
      "recipes": {},
    },
    "grep": {
      "version": "3.12",
      "source": {
        "url": "https://ftpmirror.gnu.org/grep/grep-3.12.tar.xz",
        "sha256": "2649b27c0e90e632eadcd757be06c6e9a4f48d941de51e7c0f83ff76408a07b9",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "grep/stages/temporary": [
          {
            "url": "https://ftpmirror.gnu.org/grep/grep-3.12.tar.xz",
            "sha256": "2649b27c0e90e632eadcd757be06c6e9a4f48d941de51e7c0f83ff76408a07b9",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "gzip": {
      "version": "1.14",
      "source": {
        "url": "https://ftpmirror.gnu.org/gzip/gzip-1.14.tar.xz",
        "sha256": "01a7b881bd220bfdf615f97b8718f80bdfd3f6add385b993dcf6efd14e8c0ac6",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "gzip/stages/temporary": [
          {
            "url": "https://ftpmirror.gnu.org/gzip/gzip-1.14.tar.xz",
            "sha256": "01a7b881bd220bfdf615f97b8718f80bdfd3f6add385b993dcf6efd14e8c0ac6",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "host-discover": {
      "version": "0.4.7",
      "source": {
        "url": "https://api.github.com/repos/zog144/host-discover/tarball/b61197461f2fe19fd29203a1d148a66c6ce89f6d",
        "sha256": "6cff3197a8de39f38fa017d20d058acc477a111f7a91711a29b8a86e3dbc3f29",
      },
      "upstream_revision": "b61197461f2fe19fd29203a1d148a66c6ce89f6d",
      "status": "reviewed-public-immutable-commit-pin",
      "recipes": {
        "host-discover/stages/final": [
          {
            "url": "https://api.github.com/repos/zog144/host-discover/tarball/b61197461f2fe19fd29203a1d148a66c6ce89f6d",
            "sha256": "6cff3197a8de39f38fa017d20d058acc477a111f7a91711a29b8a86e3dbc3f29",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
      "recorded_on": "2026-10-20",
    },
    "host-identify": {
      "version": "0.3.4",
      "source": {
        "url": "https://api.github.com/repos/zog144/host-identify/tarball/1a5eac0b255c995022db6a3a4c0051efffa748cc",
        "sha256": "a373a43845bb89119aec50df8d3dd1b0aa2103c37106de14aab844f3a2973e9f",
      },
      "upstream_revision": "1a5eac0b255c995022db6a3a4c0051efffa748cc",
      "status": "reviewed-public-immutable-commit-pin",
      "recipes": {
        "host-identify/stages/final": [
          {
            "url": "https://api.github.com/repos/zog144/host-identify/tarball/1a5eac0b255c995022db6a3a4c0051efffa748cc",
            "sha256": "a373a43845bb89119aec50df8d3dd1b0aa2103c37106de14aab844f3a2973e9f",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
      "recorded_on": "2026-10-20",
    },
    "host-install": {
      "version": "0.4.4",
      "source": {
        "url": "https://api.github.com/repos/zog144/host-install/tarball/f82576c4f430398bc914b3e9d56b10c366ba0eac",
        "sha256": "1fcd0c86b57d0da441cdd101f85bceb834481e313ace01e3026fcee6ef5a0521",
      },
      "upstream_revision": "f82576c4f430398bc914b3e9d56b10c366ba0eac",
      "status": "reviewed-public-immutable-commit-pin",
      "recipes": {
        "host-install/stages/final": [
          {
            "url": "https://api.github.com/repos/zog144/host-install/tarball/f82576c4f430398bc914b3e9d56b10c366ba0eac",
            "sha256": "1fcd0c86b57d0da441cdd101f85bceb834481e313ace01e3026fcee6ef5a0521",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
      "recorded_on": "2026-10-20",
    },
    "i3": {
      "version": "4.25.1",
      "source": {
        "url": "https://i3wm.org/downloads/i3-4.25.1.tar.xz",
        "sha256": "4a742bbe81b9e5ee6057f42a8e3c691d88894e93f1a5d81fe239128512ac05c0",
      },
      "upstream_revision": None,
      "status": "catalogue-only-source-pin; source-pinned-application-plan",
      "license_scope": "BSD-3-Clause primary; dependency notices pending",
      "recorded_on": "2026-10-20",
      "recipes": {
        "i3/stages/final": [
          {
            "url": "https://i3wm.org/downloads/i3-4.25.1.tar.xz",
            "sha256": "4a742bbe81b9e5ee6057f42a8e3c691d88894e93f1a5d81fe239128512ac05c0",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "iproute2": {
      "version": "7.1.0",
      "source": {
        "url": "https://www.kernel.org/pub/linux/utils/net/iproute2/iproute2-7.1.0.tar.xz",
        "sha256": "fd9fa1b95809417157ca83dd72957e3261bdbce896353cb936f80af0b33a4b5c",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-09",
      "recipes": {
        "iproute2/stages/final": [
          {
            "url": "https://www.kernel.org/pub/linux/utils/net/iproute2/iproute2-7.1.0.tar.xz",
            "sha256": "fd9fa1b95809417157ca83dd72957e3261bdbce896353cb936f80af0b33a4b5c",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "kmod": {
      "version": "34.2",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://www.kernel.org/pub/linux/utils/kernel/kmod/kmod-34.2.tar.xz",
        "sha256": "5a5d5073070cc7e0c7a7a3c6ec2a0e1780850c8b47b3e3892226b93ffcb9cb54",
      },
      "upstream_revision": None,
      "status": "lfs-release-pin; build-acceptance-pending",
      "recipes": {
        "kmod/stages/final": [
          {
            "url": "https://www.kernel.org/pub/linux/utils/kernel/kmod/kmod-34.2.tar.xz",
            "sha256": "5a5d5073070cc7e0c7a7a3c6ec2a0e1780850c8b47b3e3892226b93ffcb9cb54",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libICE": {
      "version": "1.1.2",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libICE-1.1.2.tar.xz",
        "sha256": "974e4ed414225eb3c716985df9709f4da8d22a67a2890066bc6dfc89ad298625",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libICE/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libICE-1.1.2.tar.xz",
            "sha256": "974e4ed414225eb3c716985df9709f4da8d22a67a2890066bc6dfc89ad298625",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libSM": {
      "version": "1.2.6",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libSM-1.2.6.tar.xz",
        "sha256": "be7c0abdb15cbfd29ac62573c1c82e877f9d4047ad15321e7ea97d1e43d835be",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libSM/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libSM-1.2.6.tar.xz",
            "sha256": "be7c0abdb15cbfd29ac62573c1c82e877f9d4047ad15321e7ea97d1e43d835be",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libX11": {
      "version": "1.8.13",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libX11-1.8.13.tar.xz",
        "sha256": "69606f485c2c07c14ef64f75b7bb326d48587af33795d9ab3e607c0b5f94f11c",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-plus-upstream-security-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libX11/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libX11-1.8.13.tar.xz",
            "sha256": "69606f485c2c07c14ef64f75b7bb326d48587af33795d9ab3e607c0b5f94f11c",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://gitlab.freedesktop.org/xorg/lib/libx11/-/commit/6d4432b13c0b3b6a644c13de9c793a14db48d545.patch",
            "sha256": "dd9ecf20d2ca40c7ec3d8cdf3727c729f9fae3b6cc010e9436f152ae7cd6da31",
            "destination": "patches/libx11-cve-2026-88806.patch",
            "archive": False,
          },
          {
            "url": "https://gitlab.freedesktop.org/xorg/lib/libx11/-/commit/42d0303f243002a9856c76060569a61893c670dd.patch",
            "sha256": "5e5e49db8550b909bacf5c41f277ea14b7f4daa3ac8c66c0baafd44139e59081",
            "destination": "patches/libx11-cve-2026-94283.patch",
            "archive": False,
          },
          {
            "url": "https://gitlab.freedesktop.org/xorg/lib/libx11/-/commit/1b7904002d212eed40949ccf4e8e7156f9fec0e2.patch",
            "sha256": "b9ecf90ebd157b6709584e78be5be7d50b9a116562ca62e7ace159f4425a6ab5",
            "destination": "patches/libx11-cve-2026-94284.patch",
            "archive": False,
          },
          {
            "url": "https://gitlab.freedesktop.org/xorg/lib/libx11/-/commit/980868483446f24f9658d26aa5bfa42f3da6dd3a.patch",
            "sha256": "ec730e261320385d4c65544f5b0d2beff5f69429bdd318a68a4fccde6c8238c7",
            "destination": "patches/libx11-cve-2026-94285.patch",
            "archive": False,
          },
        ],
      },
    },
    "libXau": {
      "version": "1.0.12",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/libXau-1.0.12.tar.xz",
        "sha256": "74d0e4dfa3d39ad8939e99bda37f5967aba528211076828464d2777d477fc0fb",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recipes": {
        "libXau/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/libXau-1.0.12.tar.xz",
            "sha256": "74d0e4dfa3d39ad8939e99bda37f5967aba528211076828464d2777d477fc0fb",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXdmcp": {
      "version": "1.1.5",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/libXdmcp-1.1.5.tar.xz",
        "sha256": "d8a5222828c3adab70adf69a5583f1d32eb5ece04304f7f8392b6a353aa2228c",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recipes": {
        "libXdmcp/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/libXdmcp-1.1.5.tar.xz",
            "sha256": "d8a5222828c3adab70adf69a5583f1d32eb5ece04304f7f8392b6a353aa2228c",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXext": {
      "version": "1.3.7",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXext-1.3.7.tar.xz",
        "sha256": "6c643c7035cdacf67afd68f25d01b90ef889d546c9fcd7c0adf7c2cf91e3a32d",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libXext/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXext-1.3.7.tar.xz",
            "sha256": "6c643c7035cdacf67afd68f25d01b90ef889d546c9fcd7c0adf7c2cf91e3a32d",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXfixes": {
      "version": "6.0.2",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXfixes-6.0.2.tar.xz",
        "sha256": "39f115d72d9c5f8111e4684164d3d68cc1fd21f9b27ff2401b08fddfc0f409ba",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libXfixes/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXfixes-6.0.2.tar.xz",
            "sha256": "39f115d72d9c5f8111e4684164d3d68cc1fd21f9b27ff2401b08fddfc0f409ba",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXfont2": {
      "version": "2.0.9",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXfont2-2.0.9.tar.xz",
        "sha256": "f042a370666815e7b941e9b7019024755bd1c6c2954afbfa515af378251799e2",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libXfont2/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXfont2-2.0.9.tar.xz",
            "sha256": "f042a370666815e7b941e9b7019024755bd1c6c2954afbfa515af378251799e2",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXi": {
      "version": "1.8.3",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXi-1.8.3.tar.xz",
        "sha256": "7ad60056f01af4f786cfe93b3a7707447711626fc8da2637bec71a90409babe5",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libXi/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXi-1.8.3.tar.xz",
            "sha256": "7ad60056f01af4f786cfe93b3a7707447711626fc8da2637bec71a90409babe5",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXt": {
      "version": "1.3.1",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXt-1.3.1.tar.xz",
        "sha256": "e0a774b33324f4d4c05b199ea45050f87206586d81655f8bef4dba434d931288",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libXt/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXt-1.3.1.tar.xz",
            "sha256": "e0a774b33324f4d4c05b199ea45050f87206586d81655f8bef4dba434d931288",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXtst": {
      "version": "1.2.5",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXtst-1.2.5.tar.xz",
        "sha256": "b50d4c25b97009a744706c1039c598f4d8e64910c9fde381994e1cae235d9242",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libXtst/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXtst-1.2.5.tar.xz",
            "sha256": "b50d4c25b97009a744706c1039c598f4d8e64910c9fde381994e1cae235d9242",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXv": {
      "version": "1.0.13",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXv-1.0.13.tar.xz",
        "sha256": "7d34910958e1c1f8d193d828fea1b7da192297280a35437af0692f003ba03755",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libXv/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXv-1.0.13.tar.xz",
            "sha256": "7d34910958e1c1f8d193d828fea1b7da192297280a35437af0692f003ba03755",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libevdev": {
      "version": "1.14.0",
      "source": {
        "url": "https://www.freedesktop.org/software/libevdev/libevdev-1.14.0.tar.xz",
        "sha256": "5a0966c7110648665983848bad696c7acba614a2160d2865d535397101007332",
      },
      "upstream_revision": "libevdev-1.14.0",
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libevdev/stages/final": [
          {
            "url": "https://www.freedesktop.org/software/libevdev/libevdev-1.14.0.tar.xz",
            "sha256": "5a0966c7110648665983848bad696c7acba614a2160d2865d535397101007332",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libffi": {
      "version": "3.8.0",
      "source": {
        "url": "https://github.com/libffi/libffi/releases/download/v3.8.0/libffi-3.8.0.tar.gz",
        "sha256": "7da3e2d9a171eb0a038f592ecad3ff2bb2550f3496d87b3b29ad0cf4430c0db4",
      },
      "upstream_revision": None,
      "status": "reviewed-release-pin; master-refresh-deferred",
      "recipes": {
        "libffi/stages/final": [
          {
            "url": "https://github.com/libffi/libffi/releases/download/v3.8.0/libffi-3.8.0.tar.gz",
            "sha256": "7da3e2d9a171eb0a038f592ecad3ff2bb2550f3496d87b3b29ad0cf4430c0db4",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libfontenc": {
      "version": "1.1.9",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libfontenc-1.1.9.tar.xz",
        "sha256": "9d8392705cb10803d5fe1d27d236cbab3f664e26841ce01916bbbe430cf273e2",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libfontenc/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libfontenc-1.1.9.tar.xz",
            "sha256": "9d8392705cb10803d5fe1d27d236cbab3f664e26841ce01916bbbe430cf273e2",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libpng": {
      "version": "1.6.58",
      "source": {
        "url": "https://downloads.sourceforge.net/libpng/libpng-1.6.58.tar.xz",
        "sha256": "28eb403f51f0f7405249132cecfe82ea5c0ef97f1b32c5a65828814ae0d34775",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recipes": {
        "libpng/stages/final": [
          {
            "url": "https://downloads.sourceforge.net/libpng/libpng-1.6.58.tar.xz",
            "sha256": "28eb403f51f0f7405249132cecfe82ea5c0ef97f1b32c5a65828814ae0d34775",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libseccomp": {
      "version": "2.6.0",
      "source": {
        "url": "https://github.com/seccomp/libseccomp/releases/download/v2.6.0/libseccomp-2.6.0.tar.gz",
        "sha256": "83b6085232d1588c379dc9b9cae47bb37407cf262e6e74993c61ba72d2a784dc",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-09",
      "recipes": {
        "libseccomp/stages/final": [
          {
            "url": "https://github.com/seccomp/libseccomp/releases/download/v2.6.0/libseccomp-2.6.0.tar.gz",
            "sha256": "83b6085232d1588c379dc9b9cae47bb37407cf262e6e74993c61ba72d2a784dc",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libxcb": {
      "version": "1.17.0",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/libxcb-1.17.0.tar.xz",
        "sha256": "599ebf9996710fea71622e6e184f3a8ad5b43d0e5fa8c4e407123c88a59a6d55",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recipes": {
        "libxcb/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/libxcb-1.17.0.tar.xz",
            "sha256": "599ebf9996710fea71622e6e184f3a8ad5b43d0e5fa8c4e407123c88a59a6d55",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libxcrypt": {
      "version": "4.5.2",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://github.com/besser82/libxcrypt/releases/download/v4.5.2/libxcrypt-4.5.2.tar.xz",
        "sha256": "71513a31c01a428bccd5367a32fd95f115d6dac50fb5b60c779d5c7942aec071",
      },
      "upstream_revision": None,
      "status": "lfs-release-pin; build-acceptance-pending",
      "recipes": {
        "libxcrypt/stages/final": [
          {
            "url": "https://github.com/besser82/libxcrypt/releases/download/v4.5.2/libxcrypt-4.5.2.tar.xz",
            "sha256": "71513a31c01a428bccd5367a32fd95f115d6dac50fb5b60c779d5c7942aec071",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://github.com/besser82/libxcrypt/commit/174c24d6e87aeae631bc0a7bb1ba983cf8def4de.patch",
            "sha256": "f10d86f3155e9c34e9a1d50db0e86ec6aa10a111939642623b421f5998119049",
            "destination": "patches/c23-qualifiers.patch",
            "archive": False,
          },
        ],
      },
    },
    "libxkbfile": {
      "version": "1.2.0",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libxkbfile-1.2.0.tar.xz",
        "sha256": "7f71884e5faf56fb0e823f3848599cf9b5a9afce51c90982baeb64f635233ebf",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "libxkbfile/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libxkbfile-1.2.0.tar.xz",
            "sha256": "7f71884e5faf56fb0e823f3848599cf9b5a9afce51c90982baeb64f635233ebf",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "linux": {
      "version": "7.1.8",
      "source": {
        "url": "https://www.kernel.org/pub/linux/kernel/v7.x/linux-7.1.8.tar.xz",
        "sha256": "ff01dcb449279d5b4cfccdb01fee639cf5ff1803f1749a77844dd33915422c49",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "linux/stages/api-headers": [
          {
            "url": "https://www.kernel.org/pub/linux/kernel/v7.x/linux-7.1.8.tar.xz",
            "sha256": "ff01dcb449279d5b4cfccdb01fee639cf5ff1803f1749a77844dd33915422c49",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "lz4": {
      "version": "1.10.0",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://github.com/lz4/lz4/releases/download/v1.10.0/lz4-1.10.0.tar.gz",
        "sha256": "537512904744b35e232912055ccf8ec66d768639ff3abe5788d90d792ec5f48b",
      },
      "upstream_revision": None,
      "status": "lfs-release-pin; build-acceptance-pending",
      "recipes": {
        "lz4/stages/final": [
          {
            "url": "https://github.com/lz4/lz4/releases/download/v1.10.0/lz4-1.10.0.tar.gz",
            "sha256": "537512904744b35e232912055ccf8ec66d768639ff3abe5788d90d792ec5f48b",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "m4": {
      "version": "1.4.21",
      "source": {
        "url": "https://ftpmirror.gnu.org/m4/m4-1.4.21.tar.xz",
        "sha256": "f25c6ab51548a73a75558742fb031e0625d6485fe5f9155949d6486a2408ab66",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "m4/stages/native-seed": [
          {
            "url": "https://ftp.gnu.org/gnu/m4/m4-1.4.21.tar.xz",
            "sha256": "f25c6ab51548a73a75558742fb031e0625d6485fe5f9155949d6486a2408ab66",
            "destination": "upstream",
            "archive": True,
          },
        ],
        "m4/stages/native-verification": [
          {
            "url": "https://ftp.gnu.org/gnu/m4/m4-1.4.21.tar.xz",
            "sha256": "f25c6ab51548a73a75558742fb031e0625d6485fe5f9155949d6486a2408ab66",
            "destination": "upstream",
            "archive": True,
          },
        ],
        "m4/stages/temporary": [
          {
            "url": "https://ftpmirror.gnu.org/m4/m4-1.4.21.tar.xz",
            "sha256": "f25c6ab51548a73a75558742fb031e0625d6485fe5f9155949d6486a2408ab66",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "make": {
      "version": "4.4.1",
      "source": {
        "url": "https://ftpmirror.gnu.org/make/make-4.4.1.tar.gz",
        "sha256": "dd16fb1d67bfab79a72f5e8390735c49e3e8e70b4945a15ab1f81ddb78658fb3",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "make/stages/temporary": [
          {
            "url": "https://ftpmirror.gnu.org/make/make-4.4.1.tar.gz",
            "sha256": "dd16fb1d67bfab79a72f5e8390735c49e3e8e70b4945a15ab1f81ddb78658fb3",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "meson": {
      "version": "1.12.99",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://codeload.github.com/mesonbuild/meson/tar.gz/9874cbc93553d7bf424807afbfbcb1e22447cff8",
        "sha256": "e088077333025095da5653400f7dfc52257eab31a1e85b562f48456c389b2eae",
      },
      "upstream_revision": "9874cbc93553d7bf424807afbfbcb1e22447cff8",
      "status": "new-package-exact-master-pin; build-acceptance-pending",
      "recipes": {
        "meson/stages/final": [
          {
            "url": "https://codeload.github.com/mesonbuild/meson/tar.gz/9874cbc93553d7bf424807afbfbcb1e22447cff8",
            "sha256": "e088077333025095da5653400f7dfc52257eab31a1e85b562f48456c389b2eae",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "mpc": {
      "version": "1.4.1",
      "source": {
        "url": "https://ftp.gnu.org/gnu/mpc/mpc-1.4.1.tar.xz",
        "sha256": "91204cd32f164bd3b7c992d4a6a8ce6519511aadab30f78b6982d0bf8d73e931",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "mpc/stages/final": [
          {
            "archive": True,
            "destination": "upstream",
            "sha256": "91204cd32f164bd3b7c992d4a6a8ce6519511aadab30f78b6982d0bf8d73e931",
            "url": "https://ftp.gnu.org/gnu/mpc/mpc-1.4.1.tar.xz",
          },
        ],
      },
    },
    "mpdecimal": {
      "version": "4.0.1",
      "source": {
        "url": "https://www.bytereef.org/software/mpdecimal/releases/mpdecimal-4.0.1.tar.gz",
        "sha256": "96d33abb4bb0070c7be0fed4246cd38416188325f820468214471938545b1ac8",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "mpdecimal/stages/native-environment": [
          {
            "url": "https://www.bytereef.org/software/mpdecimal/releases/mpdecimal-4.0.1.tar.gz",
            "sha256": "96d33abb4bb0070c7be0fed4246cd38416188325f820468214471938545b1ac8",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "mpfr": {
      "version": "4.2.2",
      "source": {
        "url": "https://ftp.gnu.org/gnu/mpfr/mpfr-4.2.2.tar.xz",
        "sha256": "b67ba0383ef7e8a8563734e2e889ef5ec3c3b898a01d00fa0a6869ad81c6ce01",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "mpfr/stages/final": [
          {
            "archive": True,
            "destination": "upstream",
            "sha256": "b67ba0383ef7e8a8563734e2e889ef5ec3c3b898a01d00fa0a6869ad81c6ce01",
            "url": "https://ftp.gnu.org/gnu/mpfr/mpfr-4.2.2.tar.xz",
          },
        ],
      },
    },
    "ncurses": {
      "version": "6.6",
      "source": {
        "url": "https://invisible-mirror.net/archives/ncurses/ncurses-6.6.tar.gz",
        "sha256": "355b4cbbed880b0381a04c46617b7656e362585d52e9cf84a67e2009b749ff11",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "ncurses/stages/temporary": [
          {
            "url": "https://invisible-mirror.net/archives/ncurses/ncurses-6.6.tar.gz",
            "sha256": "355b4cbbed880b0381a04c46617b7656e362585d52e9cf84a67e2009b749ff11",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "ninja": {
      "version": "1.14.0.git",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://codeload.github.com/ninja-build/ninja/tar.gz/4e4df1e567eb3c1475a51af261cba2bfff60b4be",
        "sha256": "178c9c16f6086a3b643da84910cd40db4118659263112aa982c18c42f0d05c63",
      },
      "upstream_revision": "4e4df1e567eb3c1475a51af261cba2bfff60b4be",
      "status": "new-package-exact-master-pin; build-acceptance-pending",
      "recipes": {
        "ninja/stages/final": [
          {
            "url": "https://codeload.github.com/ninja-build/ninja/tar.gz/4e4df1e567eb3c1475a51af261cba2bfff60b4be",
            "sha256": "178c9c16f6086a3b643da84910cd40db4118659263112aa982c18c42f0d05c63",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "openssl": {
      "version": "4.2.0-dev",
      "source": {
        "url": "https://codeload.github.com/openssl/openssl/tar.gz/7ef69a722c129fe446d7a1fef52ff8f12ccb010b",
        "sha256": "8167cf48814a8f6624c3c3b563abe836ada4b1a4156a1599799bbe48fd1cfec0",
      },
      "upstream_revision": "7ef69a722c129fe446d7a1fef52ff8f12ccb010b",
      "status": "October-1-master-candidate-recorded-October-3; acceptance-pending",
      "recipes": {
        "openssl/stages/final": [
          {
            "url": "https://codeload.github.com/openssl/openssl/tar.gz/7ef69a722c129fe446d7a1fef52ff8f12ccb010b",
            "sha256": "8167cf48814a8f6624c3c3b563abe836ada4b1a4156a1599799bbe48fd1cfec0",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "patch": {
      "version": "2.8",
      "source": {
        "url": "https://ftp.gnu.org/gnu/patch/patch-2.8.tar.xz",
        "sha256": "f87cee69eec2b4fcbf60a396b030ad6aa3415f192aa5f7ee84cad5e11f7f5ae3",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "patch/stages/temporary": [
          {
            "url": "https://ftp.gnu.org/gnu/patch/patch-2.8.tar.xz",
            "sha256": "f87cee69eec2b4fcbf60a396b030ad6aa3415f192aa5f7ee84cad5e11f7f5ae3",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "pcre2": {
      "version": "10.47",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://github.com/PCRE2Project/pcre2/releases/download/pcre2-10.47/pcre2-10.47.tar.bz2",
        "sha256": "47fe8c99461250d42f89e6e8fdaeba9da057855d06eb7fc08d9ca03fd08d7bc7",
      },
      "upstream_revision": None,
      "status": "lfs-release-pin; build-acceptance-pending",
      "recipes": {
        "pcre2/stages/final": [
          {
            "url": "https://github.com/PCRE2Project/pcre2/releases/download/pcre2-10.47/pcre2-10.47.tar.bz2",
            "sha256": "47fe8c99461250d42f89e6e8fdaeba9da057855d06eb7fc08d9ca03fd08d7bc7",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "perl": {
      "version": "5.44.0",
      "source": {
        "url": "https://www.cpan.org/src/5.0/perl-5.44.0.tar.xz",
        "sha256": "505cf43912e9480495c344c70260452e32aa2a73c546a026b3f100053b23ce91",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "perl/stages/native-environment": [
          {
            "url": "https://www.cpan.org/src/5.0/perl-5.44.0.tar.xz",
            "sha256": "505cf43912e9480495c344c70260452e32aa2a73c546a026b3f100053b23ce91",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "pkgconf": {
      "version": "3.0.5",
      "source": {
        "url": "https://distfiles.ariadne.space/pkgconf/pkgconf-3.0.5.tar.xz",
        "sha256": "3acd3a8a3cce65a8d620321855d92fb602e026cbe8e13ee36bdec58483b59ace",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "pkgconf/stages/final": [
          {
            "url": "https://distfiles.ariadne.space/pkgconf/pkgconf-3.0.5.tar.xz",
            "sha256": "3acd3a8a3cce65a8d620321855d92fb602e026cbe8e13ee36bdec58483b59ace",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python": {
      "version": "3.14.7",
      "source": {
        "url": "https://www.python.org/ftp/python/3.14.7/Python-3.14.7.tar.xz",
        "sha256": "3b48dac8fb59f62eaa67ac83c1eb12bda1b7a08406dd286e252c11a66be27f81",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "python/stages/native-environment": [
          {
            "url": "https://www.python.org/ftp/python/3.14.7/Python-3.14.7.tar.xz",
            "sha256": "3b48dac8fb59f62eaa67ac83c1eb12bda1b7a08406dd286e252c11a66be27f81",
            "destination": "upstream",
            "archive": True,
          },
        ],
        "python/stages/final": [
          {
            "url": "https://www.python.org/ftp/python/3.15.0/Python-3.15.0rc2.tar.xz",
            "sha256": "8d93af5eaaaea5adfd41bd786a7ba3f03f2ad1ab57c6a65e0b963deab91d5ad7",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
      "stage_versions": {
        "native-environment": "3.14.7",
        "final": "3.15.0rc2",
      },
      "notes": "Final runtime uses unmodified 3.15 release for upstream OpenSSL 4 support. Bootstrap recipe retains 3.14.7; no retroactive rebuild.",
    },
    "python-calver": {
      "version": "2025.10.20",
      "source": {
        "url": "https://files.pythonhosted.org/packages/4a/96/0c57e3e228ffc54074867406b659b197678674f1f0bf600d114965289834/calver-2025.10.20.tar.gz",
        "sha256": "c98b376c2424642224d456b2f70c51402343e008c63d204634665e1a2a2835f5",
        "filename": "calver-2025.10.20.tar.gz",
        "upload_time": "2025-10-20T20:36:52.421168Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-calver/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/4a/96/0c57e3e228ffc54074867406b659b197678674f1f0bf600d114965289834/calver-2025.10.20.tar.gz",
            "sha256": "c98b376c2424642224d456b2f70c51402343e008c63d204634665e1a2a2835f5",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-certifi": {
      "version": "2026.7.22",
      "source": {
        "url": "https://files.pythonhosted.org/packages/a3/c2/24167ea9858356b47a87a50d39908bfdb72ceeefe0041586e704e5376b3a/certifi-2026.7.22.tar.gz",
        "sha256": "741e2c3b351ddf169a738da9f2c048608ff7f2c5cc02f1ebc6b118bb090d5d55",
        "filename": "certifi-2026.7.22.tar.gz",
        "upload_time": "2026-07-22T03:35:12.644458Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-certifi/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/a3/c2/24167ea9858356b47a87a50d39908bfdb72ceeefe0041586e704e5376b3a/certifi-2026.7.22.tar.gz",
            "sha256": "741e2c3b351ddf169a738da9f2c048608ff7f2c5cc02f1ebc6b118bb090d5d55",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-cffi": {
      "version": "2.1.1",
      "source": {
        "url": "https://files.pythonhosted.org/packages/9e/ef/008a1939e372c06329a3fce4279c02f328488f3526744906eeec3da7ad5f/cffi-2.1.1.tar.gz",
        "sha256": "dd31f52ea1086513bb9df30f8fcee9b8918323ae067a3d5b78bc826a000712be",
        "filename": "cffi-2.1.1.tar.gz",
        "upload_time": "2026-08-03T21:21:18.939988Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-cffi/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/9e/ef/008a1939e372c06329a3fce4279c02f328488f3526744906eeec3da7ad5f/cffi-2.1.1.tar.gz",
            "sha256": "dd31f52ea1086513bb9df30f8fcee9b8918323ae067a3d5b78bc826a000712be",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-charset-normalizer": {
      "version": "3.5.2",
      "source": {
        "url": "https://files.pythonhosted.org/packages/33/1c/f41d4e74c28ab327ff3acd36053f7ea506c55872d7a90b0fa71aa3ab0c89/charset_normalizer-3.5.2.tar.gz",
        "sha256": "39de2a259fc954455c57274dc94c79d5842774e1247a016aff30bc0efed0f4ef",
        "filename": "charset_normalizer-3.5.2.tar.gz",
        "upload_time": "2026-09-30T04:39:23.398219Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-charset-normalizer/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/33/1c/f41d4e74c28ab327ff3acd36053f7ea506c55872d7a90b0fa71aa3ab0c89/charset_normalizer-3.5.2.tar.gz",
            "sha256": "39de2a259fc954455c57274dc94c79d5842774e1247a016aff30bc0efed0f4ef",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-cryptography": {
      "version": "50.0.2",
      "source": {
        "url": "https://files.pythonhosted.org/packages/9d/af/182eb91b0df3fe75c4d9f26fe70684569566745f6ba7e5c9c73a862c5252/cryptography-50.0.2.tar.gz",
        "sha256": "7b46165bb56eb4704e2eaaf86f3c940d19154535d9b0ca7d6d590b04060e00d5",
        "filename": "cryptography-50.0.2.tar.gz",
        "upload_time": "2026-09-30T15:30:04.884601Z",
      },
      "status": "inventoried-not-executable",
      "recipes": {
        "python-cryptography/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/9d/af/182eb91b0df3fe75c4d9f26fe70684569566745f6ba7e5c9c73a862c5252/cryptography-50.0.2.tar.gz",
            "sha256": "7b46165bb56eb4704e2eaaf86f3c940d19154535d9b0ca7d6d590b04060e00d5",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/asn1/asn1-0.24.1.crate",
            "sha256": "c9795210620c0cb3f9a7ce4f882808c38e1ef7b347c90591dceae0886e031fb1",
            "destination": "crates/asn1-0.24.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/asn1_derive/asn1_derive-0.24.1.crate",
            "sha256": "909e307f1cc32bb8bccbd98f446e6d1bf03fa30f7b53a4337da7181ad30fa11a",
            "destination": "crates/asn1_derive-0.24.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/base64/base64-0.23.0.crate",
            "sha256": "b25655df2c3cdd83c5e5b293b88acd880332b2ddadd7c30ac43144fdc0033da9",
            "destination": "crates/base64-0.23.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/bitflags/bitflags-2.13.1.crate",
            "sha256": "b588b76d00fde79687d7646a9b5bdf3cc0f655e0bbd080335a95d7e96f3587da",
            "destination": "crates/bitflags-2.13.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cc/cc-1.4.0.crate",
            "sha256": "5add81bb678e6cb321aff7fa0dc7689ad82b112dbc032cea19f91d6b8e3582b9",
            "destination": "crates/cc-1.4.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cfg-if/cfg-if-1.0.4.crate",
            "sha256": "9330f8b2ff13f34540b44e946ef35111825727b38d33286ef986142615121801",
            "destination": "crates/cfg-if-1.0.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/find-msvc-tools/find-msvc-tools-0.1.9.crate",
            "sha256": "5baebc0774151f905a1a2cc41989300b1e6fbb29aff0ceffa1064fdd3088d582",
            "destination": "crates/find-msvc-tools-0.1.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/foreign-types/foreign-types-0.3.2.crate",
            "sha256": "f6f339eb8adc052cd2ca78910fda869aefa38d22d5cb648e6485e4d3fc06f3b1",
            "destination": "crates/foreign-types-0.3.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/foreign-types-shared/foreign-types-shared-0.1.1.crate",
            "sha256": "00b0228411908ca8685dba7fc2cdd70ec9990a6e753e89b6ac91a84c40fbaf4b",
            "destination": "crates/foreign-types-shared-0.1.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/heck/heck-0.5.0.crate",
            "sha256": "2304e00983f87ffb38b55b444b5e3b60a884b5d30c0fca7d82fe33449bbe55ea",
            "destination": "crates/heck-0.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/itoa/itoa-1.0.18.crate",
            "sha256": "8f42a60cbdf9a97f5d2305f08a87dc4e09308d1276d28c869c684d7777685682",
            "destination": "crates/itoa-1.0.18",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/libc/libc-0.2.189.crate",
            "sha256": "3eaf3ede3fee6db1a4c2ee091bf8a8b4dccdc6d17f656fb07896ee72867612f2",
            "destination": "crates/libc-0.2.189",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/once_cell/once_cell-1.21.4.crate",
            "sha256": "9f7c3e4beb33f85d45ae3e3a1792185706c8e16d043238c593331cc7cd313b50",
            "destination": "crates/once_cell-1.21.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/openssl/openssl-0.10.81.crate",
            "sha256": "77823a27f0babb03091cb9ed9ef80af3b39dbc82f97e8fa530374b7dafd87a45",
            "destination": "crates/openssl-0.10.81",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/openssl-macros/openssl-macros-0.1.1.crate",
            "sha256": "a948666b637a0f465e8564c73e89d4dde00d72d4d473cc972f390fc3dcee7d9c",
            "destination": "crates/openssl-macros-0.1.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/openssl-sys/openssl-sys-0.9.117.crate",
            "sha256": "b47e7e6bb2c38cd930d25a23b40fa52e068c10e85f3e03a7f5ba5aaca5713695",
            "destination": "crates/openssl-sys-0.9.117",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pem/pem-4.0.0.crate",
            "sha256": "d354a98a3d1251555de99e8fdd8afda05573c31b82f59063a7b0a29b5527f120",
            "destination": "crates/pem-4.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pkg-config/pkg-config-0.3.33.crate",
            "sha256": "19f132c84eca552bf34cab8ec81f1c1dcc229b811638f9d283dceabe58c5569e",
            "destination": "crates/pkg-config-0.3.33",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/portable-atomic/portable-atomic-1.14.0.crate",
            "sha256": "3d20d5497ef88037a52ff98267d066e7f11fcc5e99bbfbd58a42336193aacec3",
            "destination": "crates/portable-atomic-1.14.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/proc-macro2/proc-macro2-1.0.107.crate",
            "sha256": "985e7ec9bb745e6ce6535b544d84d6cd6f7ad8bd711c398938ae983b91a766d9",
            "destination": "crates/proc-macro2-1.0.107",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pyo3/pyo3-0.29.2.crate",
            "sha256": "4688ddedf473e32662b9b067670129a8afb8c18e351482c70d62ba4a88171e8b",
            "destination": "crates/pyo3-0.29.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pyo3-build-config/pyo3-build-config-0.29.2.crate",
            "sha256": "f41027e41b4bd03f6e60f9f417fe24a6341a6bb744edd62b6f709f2a52ea30e9",
            "destination": "crates/pyo3-build-config-0.29.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pyo3-ffi/pyo3-ffi-0.29.2.crate",
            "sha256": "e591a95526fead067432c3b3a33fc74770b87b1e04e73671090d9c2055a2b327",
            "destination": "crates/pyo3-ffi-0.29.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pyo3-macros/pyo3-macros-0.29.2.crate",
            "sha256": "73225868fc1cd84eef2c3c230ddb91273bf1de46aeb8a4248da76d32a0924a1c",
            "destination": "crates/pyo3-macros-0.29.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pyo3-macros-backend/pyo3-macros-backend-0.29.2.crate",
            "sha256": "571575aa3749fa6216757dd47d2a3e7ef360f329a40f0666a9fbd14889024952",
            "destination": "crates/pyo3-macros-backend-0.29.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/quote/quote-1.0.47.crate",
            "sha256": "1fbf4db142a473a8d80c26bbf18454ed458bf8d26c8219c331daecfdbd079001",
            "destination": "crates/quote-1.0.47",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/self_cell/self_cell-1.3.0.crate",
            "sha256": "2ab42ca02749e120097e328d91d415325bdf43b1c72c4c8badf37375fe40a813",
            "destination": "crates/self_cell-1.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/shlex/shlex-2.0.1.crate",
            "sha256": "f8fadd59c855ef2080decdef8ff161eb6661b86933c9d82e5ba29dc602a55aba",
            "destination": "crates/shlex-2.0.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/syn/syn-2.0.119.crate",
            "sha256": "872831b642d1a07999a962a351ed35b955ea2cfc8f3862091e2a240a84f17297",
            "destination": "crates/syn-2.0.119",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/target-lexicon/target-lexicon-0.13.5.crate",
            "sha256": "adb6935a6f5c20170eeceb1a3835a49e12e19d792f6dd344ccc76a985ca5a6ca",
            "destination": "crates/target-lexicon-0.13.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/unicode-ident/unicode-ident-1.0.24.crate",
            "sha256": "e6e4313cd5fcd3dad5cafa179702e2b244f760991f45397d14d4ebf38247da75",
            "destination": "crates/unicode-ident-1.0.24",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/vcpkg/vcpkg-0.2.15.crate",
            "sha256": "accd4ea62f7bb7a82fe23066fb0957d48ef677f6eeb8215f372f52e48bb32426",
            "destination": "crates/vcpkg-0.2.15",
            "archive": True,
          },
        ],
      },
    },
    "python-flit-core": {
      "version": "3.12.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/69/59/b6fc2188dfc7ea4f936cd12b49d707f66a1cb7a1d2c16172963534db741b/flit_core-3.12.0.tar.gz",
        "sha256": "18f63100d6f94385c6ed57a72073443e1a71a4acb4339491615d0f16d6ff01b2",
        "filename": "flit_core-3.12.0.tar.gz",
        "upload_time": "2025-03-25T08:03:23.969347Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-flit-core/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/69/59/b6fc2188dfc7ea4f936cd12b49d707f66a1cb7a1d2c16172963534db741b/flit_core-3.12.0.tar.gz",
            "sha256": "18f63100d6f94385c6ed57a72073443e1a71a4acb4339491615d0f16d6ff01b2",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-hatch-vcs": {
      "version": "0.5.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/6b/b0/4cc743d38adbee9d57d786fa496ed1daadb17e48589b6da8fa55717a0746/hatch_vcs-0.5.0.tar.gz",
        "sha256": "0395fa126940340215090c344a2bf4e2a77bcbe7daab16f41b37b98c95809ff9",
        "filename": "hatch_vcs-0.5.0.tar.gz",
        "upload_time": "2025-05-27T05:16:04.490926Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-hatch-vcs/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/6b/b0/4cc743d38adbee9d57d786fa496ed1daadb17e48589b6da8fa55717a0746/hatch_vcs-0.5.0.tar.gz",
            "sha256": "0395fa126940340215090c344a2bf4e2a77bcbe7daab16f41b37b98c95809ff9",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-hatchling": {
      "version": "1.32.4",
      "source": {
        "url": "https://files.pythonhosted.org/packages/f6/97/b5312f01a8c6daf729a9d272dd442e0c546dbcc630495788786c4b567ed0/hatchling-1.32.4.tar.gz",
        "sha256": "c4468f73144c054d2aab4ef0f0378c43b9878bf07f8ffd6b79690e970d375f07",
        "filename": "hatchling-1.32.4.tar.gz",
        "upload_time": "2026-09-20T22:48:45.398505Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-hatchling/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/f6/97/b5312f01a8c6daf729a9d272dd442e0c546dbcc630495788786c4b567ed0/hatchling-1.32.4.tar.gz",
            "sha256": "c4468f73144c054d2aab4ef0f0378c43b9878bf07f8ffd6b79690e970d375f07",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-http-message-signatures": {
      "version": "2.0.1",
      "source": {
        "url": "https://files.pythonhosted.org/packages/80/95/083707b15af3bdbb6c9e54ae7f448046f7ab55f9eaa5cccdc5dd23791d15/http_message_signatures-2.0.1.tar.gz",
        "sha256": "394545b0cc296a4fd45166f57056e7e029dcd5b91d9bf549e108c96c23aa1cba",
        "filename": "http_message_signatures-2.0.1.tar.gz",
        "upload_time": "2026-01-19T04:01:07.277093Z",
      },
      "status": "reviewed-executable-recipe-existing-pin",
      "recipes": {
        "python-http-message-signatures/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/80/95/083707b15af3bdbb6c9e54ae7f448046f7ab55f9eaa5cccdc5dd23791d15/http_message_signatures-2.0.1.tar.gz",
            "sha256": "394545b0cc296a4fd45166f57056e7e029dcd5b91d9bf549e108c96c23aa1cba",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-idna": {
      "version": "3.20",
      "source": {
        "url": "https://files.pythonhosted.org/packages/f5/08/8eea9d4b8302028f3abb2c0813953f7aec26d33b7a8960ed760e65ff29fa/idna-3.20.tar.gz",
        "sha256": "a7db850025b95ded1eae8a46181a1a6c56c92c96f0e2b005d9ff8dc0210cab44",
        "filename": "idna-3.20.tar.gz",
        "upload_time": "2026-09-17T14:11:04.752193Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-idna/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/f5/08/8eea9d4b8302028f3abb2c0813953f7aec26d33b7a8960ed760e65ff29fa/idna-3.20.tar.gz",
            "sha256": "a7db850025b95ded1eae8a46181a1a6c56c92c96f0e2b005d9ff8dc0210cab44",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-installer": {
      "version": "1.0.1",
      "source": {
        "url": "https://files.pythonhosted.org/packages/06/fe/b9f481cf0cc867958a21338baa900357b7b7d86cac9b025948049d77923c/installer-1.0.1.tar.gz",
        "sha256": "052c7fc3721d54c696e2dea019be67539d7b144e924f559f54beb3121831c364",
        "filename": "installer-1.0.1.tar.gz",
        "upload_time": "2026-05-11T18:13:28.158660Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-installer/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/06/fe/b9f481cf0cc867958a21338baa900357b7b7d86cac9b025948049d77923c/installer-1.0.1.tar.gz",
            "sha256": "052c7fc3721d54c696e2dea019be67539d7b144e924f559f54beb3121831c364",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-jinja2": {
      "version": "3.2.0.dev0",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://codeload.github.com/pallets/jinja/tar.gz/5ef70112a1ff19c05324ff889dd30405b1002044",
        "sha256": "76434a7f09c8a761d857853fa8d836037bc44ceb5d164a97507b4d765713e18a",
      },
      "upstream_revision": "5ef70112a1ff19c05324ff889dd30405b1002044",
      "status": "new-reviewed-source-pin; acceptance-pending",
      "recipes": {
        "python-jinja2/stages/final": [
          {
            "url": "https://codeload.github.com/pallets/jinja/tar.gz/5ef70112a1ff19c05324ff889dd30405b1002044",
            "sha256": "76434a7f09c8a761d857853fa8d836037bc44ceb5d164a97507b4d765713e18a",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-libevdev": {
      "version": "0.13.1",
      "source": {
        "url": "https://files.pythonhosted.org/packages/source/l/libevdev/libevdev-0.13.1.tar.gz",
        "sha256": "dc3369cd1401767b9ecb1117cd6b73faba9038e3bd9e1695a710a9e9d9415e8d",
      },
      "upstream_revision": "0.13.1",
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "python-libevdev/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/source/l/libevdev/libevdev-0.13.1.tar.gz",
            "sha256": "dc3369cd1401767b9ecb1117cd6b73faba9038e3bd9e1695a710a9e9d9415e8d",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-markupsafe": {
      "version": "3.1.0.dev0",
      "recorded_on": "2026-10-07",
      "source": {
        "url": "https://codeload.github.com/pallets/markupsafe/tar.gz/4e111271b1494995708a9e878a10829b5e10c7ba",
        "sha256": "ed32259f070210aee6a4be32b4495d06e7dc86732f2227f1270300db8e199d39",
      },
      "upstream_revision": "4e111271b1494995708a9e878a10829b5e10c7ba",
      "status": "new-reviewed-source-pin; acceptance-pending",
      "recipes": {
        "python-markupsafe/stages/final": [
          {
            "url": "https://codeload.github.com/pallets/markupsafe/tar.gz/4e111271b1494995708a9e878a10829b5e10c7ba",
            "sha256": "ed32259f070210aee6a4be32b4495d06e7dc86732f2227f1270300db8e199d39",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-maturin": {
      "version": "1.15.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/b9/c8/22e5e21b2679c9bce6415ca578034ca2cc9316be0642ae21e051a2d5198c/maturin-1.15.0.tar.gz",
        "sha256": "94b26cc8e8aba61a5f2099715fe640e18c5f678e9a500408b38761263954228a",
        "filename": "maturin-1.15.0.tar.gz",
        "upload_time": "2026-08-24T12:11:22.665493Z",
      },
      "status": "authored-awaiting-live-acceptance; exact-sdist-crate-and-supplementary-license-closure-pinned",
      "recipes": {
        "python-maturin/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/b9/c8/22e5e21b2679c9bce6415ca578034ca2cc9316be0642ae21e051a2d5198c/maturin-1.15.0.tar.gz",
            "sha256": "94b26cc8e8aba61a5f2099715fe640e18c5f678e9a500408b38761263954228a",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/adler2/adler2-2.0.1.crate",
            "sha256": "320119579fcad9c21884f5c4861d16174d0e06250625266f50fe6898340abefa",
            "destination": "crates/adler2-2.0.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/aho-corasick/aho-corasick-1.1.4.crate",
            "sha256": "ddd31a130427c27518df266943a5308ed92d4b226cc639f5a8f1002816174301",
            "destination": "crates/aho-corasick-1.1.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/allocator-api2/allocator-api2-0.2.21.crate",
            "sha256": "683d7910e743518b0e34f1186f92494becacb047c7b6bf616c96772180fef923",
            "destination": "crates/allocator-api2-0.2.21",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/anstream/anstream-1.0.0.crate",
            "sha256": "824a212faf96e9acacdbd09febd34438f8f711fb84e09a8916013cd7815ca28d",
            "destination": "crates/anstream-1.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/anstyle/anstyle-1.0.14.crate",
            "sha256": "940b3a0ca603d1eade50a4846a2afffd5ef57a9feac2c0e2ec2e14f9ead76000",
            "destination": "crates/anstyle-1.0.14",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/anstyle-parse/anstyle-parse-1.0.0.crate",
            "sha256": "52ce7f38b242319f7cabaa6813055467063ecdc9d355bbb4ce0c68908cd8130e",
            "destination": "crates/anstyle-parse-1.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/anstyle-query/anstyle-query-1.1.5.crate",
            "sha256": "40c48f72fd53cd289104fc64099abca73db4166ad86ea0b4341abe65af83dadc",
            "destination": "crates/anstyle-query-1.1.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/anstyle-wincon/anstyle-wincon-3.0.11.crate",
            "sha256": "291e6a250ff86cd4a820112fb8898808a366d8f9f58ce16d1f538353ad55747d",
            "destination": "crates/anstyle-wincon-3.0.11",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/anyhow/anyhow-1.0.103.crate",
            "sha256": "2a4385e2e34eb35d6b3efe798b9eb88096925d87726c0798709bf56d9ed84af3",
            "destination": "crates/anyhow-1.0.103",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/ar_archive_writer/ar_archive_writer-0.5.1.crate",
            "sha256": "7eb93bbb63b9c227414f6eb3a0adfddca591a8ce1e9b60661bb08969b87e340b",
            "destination": "crates/ar_archive_writer-0.5.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/arwen/arwen-0.0.5.crate",
            "sha256": "d44cbd9bd79165abe331ebabb9dd4d59a5dc93791be33ff15ebd71baaadc85ba",
            "destination": "crates/arwen-0.0.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/arwen-codesign/arwen-codesign-0.0.1-alpha.1.crate",
            "sha256": "35d7a19757bfe3658d5a95bf25a0492f29ebb21933549bdbfa4075c895510124",
            "destination": "crates/arwen-codesign-0.0.1-alpha.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/autocfg/autocfg-1.5.0.crate",
            "sha256": "c08606f8c3cbf4ce6ec8e28fb0014a2c086708fe954eaa885384a6165172e7e8",
            "destination": "crates/autocfg-1.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/automod/automod-1.0.16.crate",
            "sha256": "e8b5778837666541195063243828c5b6139221b47dc4ec3ba81738e532469ab1",
            "destination": "crates/automod-1.0.16",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/base64/base64-0.22.1.crate",
            "sha256": "72b3254f16251a8381aa12e40e3c4d2f0199f8c6508fbecb9d91f575e0fbb8c6",
            "destination": "crates/base64-0.22.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/base64ct/base64ct-1.8.3.crate",
            "sha256": "2af50177e190e07a26ab74f8b1efbfe2ef87da2116221318cb1c2e82baf7de06",
            "destination": "crates/base64ct-1.8.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/bitflags/bitflags-2.11.1.crate",
            "sha256": "c4512299f36f043ab09a583e57bceb5a5aab7a73db1805848e8fef3c9e8c78b3",
            "destination": "crates/bitflags-2.11.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/block-buffer/block-buffer-0.10.4.crate",
            "sha256": "3078c7629b62d3f0439517fa394996acacc5cbc91c5a20d8c658e77abd503a71",
            "destination": "crates/block-buffer-0.10.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/block-buffer/block-buffer-0.12.0.crate",
            "sha256": "cdd35008169921d80bc60d3d0ab416eecb028c4cd653352907921d95084790be",
            "destination": "crates/block-buffer-0.12.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/borrow-or-share/borrow-or-share-0.2.4.crate",
            "sha256": "dc0b364ead1874514c8c2855ab558056ebfeb775653e7ae45ff72f28f8f3166c",
            "destination": "crates/borrow-or-share-0.2.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/boxcar/boxcar-0.2.14.crate",
            "sha256": "36f64beae40a84da1b4b26ff2761a5b895c12adc41dc25aaee1c4f2bbfe97a6e",
            "destination": "crates/boxcar-0.2.14",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/bstr/bstr-1.12.1.crate",
            "sha256": "63044e1ae8e69f3b5a92c736ca6269b8d12fa7efe39bf34ddb06d102cf0e2cab",
            "destination": "crates/bstr-1.12.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/bumpalo/bumpalo-3.20.2.crate",
            "sha256": "5d20789868f4b01b2f2caec9f5c4e0213b41e3e5702a50157d699ae31ced2fcb",
            "destination": "crates/bumpalo-3.20.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/byteorder/byteorder-1.5.0.crate",
            "sha256": "1fd0f2584146f6f2ef48085050886acf353beff7305ebd1ae69500e27c67f64b",
            "destination": "crates/byteorder-1.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/bytes/bytes-1.11.1.crate",
            "sha256": "1e748733b7cbc798e1434b6ac524f0c1ff2ab456fe201501e6497c8417a4fc33",
            "destination": "crates/bytes-1.11.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/bytesize/bytesize-2.3.1.crate",
            "sha256": "6bd91ee7b2422bcb158d90ef4d14f75ef67f340943fc4149891dcce8f8b972a3",
            "destination": "crates/bytesize-2.3.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/bzip2/bzip2-0.6.1.crate",
            "sha256": "f3a53fac24f34a81bc9954b5d6cfce0c21e18ec6959f44f56e8e90e4bb7c346c",
            "destination": "crates/bzip2-0.6.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cab/cab-0.6.0.crate",
            "sha256": "171228650e6721d5acc0868a462cd864f49ac5f64e4a42cde270406e64e404d2",
            "destination": "crates/cab-0.6.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/camino/camino-1.2.2.crate",
            "sha256": "e629a66d692cb9ff1a1c664e41771b3dcaf961985a9774c0eb0bd1b51cf60a48",
            "destination": "crates/camino-1.2.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo-config2/cargo-config2-0.1.44.crate",
            "sha256": "25ada53f7339c78084fb37d7e17f34e76537541c4fbb02fa3a2baa14b8faad37",
            "destination": "crates/cargo-config2-0.1.44",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo-cyclonedx/cargo-cyclonedx-0.5.9.crate",
            "sha256": "5d162f67705f0f5038759d73bf546a083bf30e8677c2e944b416bca48d9d69a8",
            "destination": "crates/cargo-cyclonedx-0.5.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo-lock/cargo-lock-10.1.0.crate",
            "sha256": "c06acb4f71407ba205a07cb453211e0e6a67b21904e47f6ba1f9589e38f2e454",
            "destination": "crates/cargo-lock-10.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo-options/cargo-options-0.8.1.crate",
            "sha256": "b916a16b2a4b0ce91d46e42c51b7fc42e754220a4cc8bbfd1947efaafea99af7",
            "destination": "crates/cargo-options-0.8.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo-platform/cargo-platform-0.1.9.crate",
            "sha256": "e35af189006b9c0f00a064685c727031e3ed2d8020f7ba284d78cc2671bd36ea",
            "destination": "crates/cargo-platform-0.1.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo-platform/cargo-platform-0.3.2.crate",
            "sha256": "87a0c0e6148f11f01f32650a2ea02d532b2ad4e81d8bd41e6e565b5adc5e6082",
            "destination": "crates/cargo-platform-0.3.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo-xwin/cargo-xwin-0.23.1.crate",
            "sha256": "08fe6fef95319ecc03c40127b2af811522b7918b05502ebb35b2972208993a57",
            "destination": "crates/cargo-xwin-0.23.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo-zigbuild/cargo-zigbuild-0.23.1.crate",
            "sha256": "9840ba8824cf43c7efb04a268090199072ad3ca8c65c386132909aee1bd4d4bf",
            "destination": "crates/cargo-zigbuild-0.23.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo_metadata/cargo_metadata-0.18.1.crate",
            "sha256": "2d886547e41f740c616ae73108f6eb70afe6d940c7bc697cb30f13daec073037",
            "destination": "crates/cargo_metadata-0.18.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cargo_metadata/cargo_metadata-0.23.1.crate",
            "sha256": "ef987d17b0a113becdd19d3d0022d04d7ef41f9efe4f3fb63ac44ba61df3ade9",
            "destination": "crates/cargo_metadata-0.23.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cbindgen/cbindgen-0.29.2.crate",
            "sha256": "befbfd072a8e81c02f8c507aefce431fe5e7d051f83d48a23ffc9b9fe5a11799",
            "destination": "crates/cbindgen-0.29.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cc/cc-1.2.60.crate",
            "sha256": "43c5703da9466b66a946814e1adf53ea2c90f10063b86290cc9eb67ce3478a20",
            "destination": "crates/cc-1.2.60",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cesu8/cesu8-1.1.0.crate",
            "sha256": "6d43a04d8753f35258c91f8ec639f792891f748a1edbd759cf1dcea3382ad83c",
            "destination": "crates/cesu8-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cfb/cfb-0.14.0.crate",
            "sha256": "a347dcabdae9c31b0825fd6a8bed285ec9c2acb89c47827126d52fa4f59cece3",
            "destination": "crates/cfb-0.14.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cfg-if/cfg-if-1.0.4.crate",
            "sha256": "9330f8b2ff13f34540b44e946ef35111825727b38d33286ef986142615121801",
            "destination": "crates/cfg-if-1.0.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cfg_aliases/cfg_aliases-0.2.1.crate",
            "sha256": "613afe47fcd5fac7ccf1db93babcb082c5994d996f20b8b159f2ad1658eb5724",
            "destination": "crates/cfg_aliases-0.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/charset/charset-0.1.5.crate",
            "sha256": "f1f927b07c74ba84c7e5fe4db2baeb3e996ab2688992e39ac68ce3220a677c7e",
            "destination": "crates/charset-0.1.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/chumsky/chumsky-0.12.0.crate",
            "sha256": "4ba4a05c9ce83b07de31b31c874e87c069881ac4355db9e752e3a55c11ec75a6",
            "destination": "crates/chumsky-0.12.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/clap/clap-4.6.1.crate",
            "sha256": "1ddb117e43bbf7dacf0a4190fef4d345b9bad68dfc649cb349e7d17d28428e51",
            "destination": "crates/clap-4.6.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/clap_builder/clap_builder-4.6.0.crate",
            "sha256": "714a53001bf66416adb0e2ef5ac857140e7dc3a0c48fb28b2f10762fc4b5069f",
            "destination": "crates/clap_builder-4.6.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/clap_complete/clap_complete-4.6.2.crate",
            "sha256": "3ff7a1dccbdd8b078c2bdebff47e404615151534d5043da397ec50286816f9cb",
            "destination": "crates/clap_complete-4.6.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/clap_complete_command/clap_complete_command-0.6.1.crate",
            "sha256": "da8e198c052315686d36371e8a3c5778b7852fc75cc313e4e11eeb7a644a1b62",
            "destination": "crates/clap_complete_command-0.6.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/clap_complete_nushell/clap_complete_nushell-4.6.0.crate",
            "sha256": "fbb9e9715d29a754b468591be588f6b926f5b0a1eb6a8b62acabeb66ff84d897",
            "destination": "crates/clap_complete_nushell-4.6.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/clap_derive/clap_derive-4.6.1.crate",
            "sha256": "f2ce8604710f6733aa641a2b3731eaa1e8b3d9973d5e3565da11800813f997a9",
            "destination": "crates/clap_derive-4.6.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/clap_lex/clap_lex-1.1.0.crate",
            "sha256": "c8d4a3bb8b1e0c1050499d1815f5ab16d04f0959b233085fb31653fbfc9d98f9",
            "destination": "crates/clap_lex-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cli-table/cli-table-0.5.0.crate",
            "sha256": "14da8d951cef7cc4f13ccc9b744d736963d57863c7e6fc33c070ea274546082c",
            "destination": "crates/cli-table-0.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/colorchoice/colorchoice-1.0.5.crate",
            "sha256": "1d07550c9036bf2ae0c684c4297d503f838287c83c53686d05370d0e139ae570",
            "destination": "crates/colorchoice-1.0.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/combine/combine-4.6.7.crate",
            "sha256": "ba5a308b75df32fe02788e748662718f03fde005016435c444eea572398219fd",
            "destination": "crates/combine-4.6.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/configparser/configparser-3.1.0.crate",
            "sha256": "e57e3272f0190c3f1584272d613719ba5fc7df7f4942fe542e63d949cf3a649b",
            "destination": "crates/configparser-3.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/console/console-0.16.3.crate",
            "sha256": "d64e8af5551369d19cf50138de61f1c42074ab970f74e99be916646777f8fc87",
            "destination": "crates/console-0.16.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/const-oid/const-oid-0.10.2.crate",
            "sha256": "a6ef517f0926dd24a1582492c791b6a4818a4d94e789a334894aa15b0d12f55c",
            "destination": "crates/const-oid-0.10.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/content_inspector/content_inspector-0.2.4.crate",
            "sha256": "b7bda66e858c683005a53a9a60c69a4aca7eeaa45d124526e389f7aec8e62f38",
            "destination": "crates/content_inspector-0.2.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cookie/cookie-0.18.1.crate",
            "sha256": "4ddef33a339a91ea89fb53151bd0a4689cfce27055c291dfa69945475d22c747",
            "destination": "crates/cookie-0.18.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cookie_store/cookie_store-0.22.1.crate",
            "sha256": "15b2c103cf610ec6cae3da84a766285b42fd16aad564758459e6ecf128c75206",
            "destination": "crates/cookie_store-0.22.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/core-foundation/core-foundation-0.9.4.crate",
            "sha256": "91e195e091a93c46f7102ec7818a2aa394e1e1771c3ab4825963fa03e45afb8f",
            "destination": "crates/core-foundation-0.9.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/core-foundation/core-foundation-0.10.1.crate",
            "sha256": "b2a6cd9ae233e7f62ba4e9353e81a88df7fc8a5987b8d445b4d90c879bd156f6",
            "destination": "crates/core-foundation-0.10.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/core-foundation-sys/core-foundation-sys-0.8.7.crate",
            "sha256": "773648b94d0e5d620f64f280777445740e61fe701025087ec8b57f45c791888b",
            "destination": "crates/core-foundation-sys-0.8.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cpufeatures/cpufeatures-0.2.17.crate",
            "sha256": "59ed5838eebb26a2bb2e58f6d5b5316989ae9d08bab10e0e6d103e656d1b0280",
            "destination": "crates/cpufeatures-0.2.17",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cpufeatures/cpufeatures-0.3.0.crate",
            "sha256": "8b2a41393f66f16b0823bb79094d54ac5fbd34ab292ddafb9a0456ac9f87d201",
            "destination": "crates/cpufeatures-0.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/crc/crc-3.4.0.crate",
            "sha256": "5eb8a2a1cd12ab0d987a5d5e825195d372001a4094a0376319d5a0ad71c1ba0d",
            "destination": "crates/crc-3.4.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/crc-catalog/crc-catalog-2.4.0.crate",
            "sha256": "19d374276b40fb8bbdee95aef7c7fa6b5316ec764510eb64b8dd0e2ed0d7e7f5",
            "destination": "crates/crc-catalog-2.4.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/crc32fast/crc32fast-1.5.0.crate",
            "sha256": "9481c1c90cbf2ac953f07c8d4a58aa3945c425b7185c9154d67a65e4230da511",
            "destination": "crates/crc32fast-1.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/crossbeam-channel/crossbeam-channel-0.5.15.crate",
            "sha256": "82b8f8f868b36967f9606790d1903570de9ceaf870a7bf9fbbd3016d636a2cb2",
            "destination": "crates/crossbeam-channel-0.5.15",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/crossbeam-deque/crossbeam-deque-0.8.6.crate",
            "sha256": "9dd111b7b7f7d55b72c0a6ae361660ee5853c9af73f70c3c2ef6858b950e2e51",
            "destination": "crates/crossbeam-deque-0.8.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/crossbeam-epoch/crossbeam-epoch-0.9.20.crate",
            "sha256": "2d6914041f254d6e9176c01941b21115dcfb7089e55135a35411081bd106ef3f",
            "destination": "crates/crossbeam-epoch-0.9.20",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/crossbeam-utils/crossbeam-utils-0.8.21.crate",
            "sha256": "d0a5c400df2834b80a4c3327b3aad3a4c4cd4de0629063962b03235697506a28",
            "destination": "crates/crossbeam-utils-0.8.21",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/crypto-common/crypto-common-0.1.7.crate",
            "sha256": "78c8292055d1c1df0cce5d180393dc8cce0abec0a7102adb6c7b1eef6016d60a",
            "destination": "crates/crypto-common-0.1.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/crypto-common/crypto-common-0.2.1.crate",
            "sha256": "77727bb15fa921304124b128af125e7e3b968275d1b108b379190264f4423710",
            "destination": "crates/crypto-common-0.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cyclonedx-bom/cyclonedx-bom-0.8.1.crate",
            "sha256": "3132b69ba8c13808bd2fa5748ac5b9816eb4f4e1f0bff6b7f9254a5940dcdeef",
            "destination": "crates/cyclonedx-bom-0.8.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/cyclonedx-bom-macros/cyclonedx-bom-macros-0.1.0.crate",
            "sha256": "c50341f21df64b412b4f917e34b7aa786c092d64f3f905f478cb76950c7e980c",
            "destination": "crates/cyclonedx-bom-macros-0.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/data-encoding/data-encoding-2.10.0.crate",
            "sha256": "d7a1e2f27636f116493b8b860f5546edb47c8d8f8ea73e1d2a20be88e28d1fea",
            "destination": "crates/data-encoding-2.10.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/der/der-0.8.0.crate",
            "sha256": "71fd89660b2dc699704064e59e9dba0147b903e85319429e131620d022be411b",
            "destination": "crates/der-0.8.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/deranged/deranged-0.5.8.crate",
            "sha256": "7cd812cc2bc1d69d4764bd80df88b4317eaef9e773c75226407d9bc0876b211c",
            "destination": "crates/deranged-0.5.8",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/dialoguer/dialoguer-0.12.0.crate",
            "sha256": "25f104b501bf2364e78d0d3974cbc774f738f5865306ed128e1e0d7499c0ad96",
            "destination": "crates/dialoguer-0.12.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/diff/diff-0.1.13.crate",
            "sha256": "56254986775e3233ffa9c4d7d3faaf6d36a2c09d30b20687e9f88bc8bafc16c8",
            "destination": "crates/diff-0.1.13",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/digest/digest-0.10.7.crate",
            "sha256": "9ed9a281f7bc9b7576e61468ba615a66a5c8cfdff42420a70aa82701a3b1e292",
            "destination": "crates/digest-0.10.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/digest/digest-0.11.2.crate",
            "sha256": "4850db49bf08e663084f7fb5c87d202ef91a3907271aff24a94eb97ff039153c",
            "destination": "crates/digest-0.11.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/dirs/dirs-6.0.0.crate",
            "sha256": "c3e8aa94d75141228480295a7d0e7feb620b1a5ad9f12bc40be62411e38cce4e",
            "destination": "crates/dirs-6.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/dirs-sys/dirs-sys-0.5.0.crate",
            "sha256": "e01a3366d27ee9890022452ee61b2b63a67e6f13f58900b651ff5665f0bb1fab",
            "destination": "crates/dirs-sys-0.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/displaydoc/displaydoc-0.2.5.crate",
            "sha256": "97369cbbc041bc366949bc74d34658d6cda5621039731c6310521892a3a20ae0",
            "destination": "crates/displaydoc-0.2.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/dissimilar/dissimilar-1.0.11.crate",
            "sha256": "aeda16ab4059c5fd2a83f2b9c9e9c981327b18aa8e3b313f7e6563799d4f093e",
            "destination": "crates/dissimilar-1.0.11",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/document-features/document-features-0.2.12.crate",
            "sha256": "d4b8a88685455ed29a21542a33abd9cb6510b6b129abadabdcef0f4c55bc8f61",
            "destination": "crates/document-features-0.2.12",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/dunce/dunce-1.0.5.crate",
            "sha256": "92773504d58c093f6de2459af4af33faa518c13451eb8f2b5698ed3d36e7c813",
            "destination": "crates/dunce-1.0.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/dyn-clone/dyn-clone-1.0.20.crate",
            "sha256": "d0881ea181b1df73ff77ffaaf9c7544ecc11e82fba9b5f27b262a3c73a332555",
            "destination": "crates/dyn-clone-1.0.20",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/either/either-1.15.0.crate",
            "sha256": "48c757948c5ede0e46177b7add2e67155f70e33c07fea8284df6576da70b3719",
            "destination": "crates/either-1.15.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/encode_unicode/encode_unicode-1.0.0.crate",
            "sha256": "34aa73646ffb006b8f5147f3dc182bd4bcb190227ce861fc4a4844bf8e3cb2c0",
            "destination": "crates/encode_unicode-1.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/encoding_rs/encoding_rs-0.8.35.crate",
            "sha256": "75030f3c4f45dafd7586dd6780965a8c7e8e285a5ecb86713e63a79c5b2766f3",
            "destination": "crates/encoding_rs-0.8.35",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/env_logger/env_logger-0.10.2.crate",
            "sha256": "4cd405aab171cb85d6735e5c8d9db038c17d3ca007a4d2c25f337935c3d90580",
            "destination": "crates/env_logger-0.10.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/equivalent/equivalent-1.0.2.crate",
            "sha256": "877a4ace8713b0bcf2a4e7eec82529c029f1d0619886d18145fea96c3ffe5c0f",
            "destination": "crates/equivalent-1.0.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/errno/errno-0.3.14.crate",
            "sha256": "39cab71617ae0d63f51a36d69f866391735b51691dbda63cf6f96d042b63efeb",
            "destination": "crates/errno-0.3.14",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/expect-test/expect-test-1.5.1.crate",
            "sha256": "63af43ff4431e848fb47472a920f14fa71c24de13255a5692e93d4e90302acb0",
            "destination": "crates/expect-test-1.5.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/fastrand/fastrand-2.4.1.crate",
            "sha256": "9f1f227452a390804cdb637b74a86990f2a7d7ba4b7d5693aac9b4dd6defd8d6",
            "destination": "crates/fastrand-2.4.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/fat-macho/fat-macho-0.4.10.crate",
            "sha256": "a64465b99fa411ca36a47048e9b1deec20f609b072711e3949e6d135403ea16d",
            "destination": "crates/fat-macho-0.4.10",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/filetime/filetime-0.2.27.crate",
            "sha256": "f98844151eee8917efc50bd9e8318cb963ae8b297431495d3f758616ea5c57db",
            "destination": "crates/filetime-0.2.27",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/find-msvc-tools/find-msvc-tools-0.1.9.crate",
            "sha256": "5baebc0774151f905a1a2cc41989300b1e6fbb29aff0ceffa1064fdd3088d582",
            "destination": "crates/find-msvc-tools-0.1.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/flate2/flate2-1.1.9.crate",
            "sha256": "843fba2746e448b37e26a819579957415c8cef339bf08564fe8b7ddbd959573c",
            "destination": "crates/flate2-1.1.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/fluent-uri/fluent-uri-0.4.1.crate",
            "sha256": "bc74ac4d8359ae70623506d512209619e5cf8f347124910440dbc221714b328e",
            "destination": "crates/fluent-uri-0.4.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/fnv/fnv-1.0.7.crate",
            "sha256": "3f9eec918d3f24069decb9af1554cad7c880e2da24a9afd88aca000531ab82c1",
            "destination": "crates/fnv-1.0.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/foldhash/foldhash-0.1.5.crate",
            "sha256": "d9c4f5dac5e15c24eb999c26181a6ca40b39fe946cbe4c263c7209467bc83af2",
            "destination": "crates/foldhash-0.1.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/foldhash/foldhash-0.2.0.crate",
            "sha256": "77ce24cb58228fbb8aa041425bb1050850ac19177686ea6e0f41a70416f56fdb",
            "destination": "crates/foldhash-0.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/foreign-types/foreign-types-0.3.2.crate",
            "sha256": "f6f339eb8adc052cd2ca78910fda869aefa38d22d5cb648e6485e4d3fc06f3b1",
            "destination": "crates/foreign-types-0.3.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/foreign-types-shared/foreign-types-shared-0.1.1.crate",
            "sha256": "00b0228411908ca8685dba7fc2cdd70ec9990a6e753e89b6ac91a84c40fbaf4b",
            "destination": "crates/foreign-types-shared-0.1.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/form_urlencoded/form_urlencoded-1.2.2.crate",
            "sha256": "cb4cb245038516f5f85277875cdaa4f7d2c9a0fa0468de06ed190163b1581fcf",
            "destination": "crates/form_urlencoded-1.2.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/fs-err/fs-err-3.3.0.crate",
            "sha256": "73fde052dbfc920003cfd2c8e2c6e6d4cc7c1091538c3a24226cec0665ab08c0",
            "destination": "crates/fs-err-3.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/fs4/fs4-0.13.1.crate",
            "sha256": "8640e34b88f7652208ce9e88b1a37a2ae95227d84abec377ccd3c5cfeb141ed4",
            "destination": "crates/fs4-0.13.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/futures-core/futures-core-0.3.32.crate",
            "sha256": "7e3450815272ef58cec6d564423f6e755e25379b217b0bc688e295ba24df6b1d",
            "destination": "crates/futures-core-0.3.32",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/futures-macro/futures-macro-0.3.32.crate",
            "sha256": "e835b70203e41293343137df5c0664546da5745f82ec9b84d40be8336958447b",
            "destination": "crates/futures-macro-0.3.32",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/futures-task/futures-task-0.3.32.crate",
            "sha256": "037711b3d59c33004d3856fbdc83b99d4ff37a24768fa1be9ce3538a1cde4393",
            "destination": "crates/futures-task-0.3.32",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/futures-timer/futures-timer-3.0.3.crate",
            "sha256": "f288b0a4f20f9a56b5d1da57e2227c661b7b16168e2f72365f57b63326e29b24",
            "destination": "crates/futures-timer-3.0.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/futures-util/futures-util-0.3.32.crate",
            "sha256": "389ca41296e6190b48053de0321d02a77f32f8a5d2461dd38762c0593805c6d6",
            "destination": "crates/futures-util-0.3.32",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/generic-array/generic-array-0.14.7.crate",
            "sha256": "85649ca51fd72272d7821adaf274ad91c288277713d9c18820d8499a7ff69e9a",
            "destination": "crates/generic-array-0.14.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/getrandom/getrandom-0.2.17.crate",
            "sha256": "ff2abc00be7fca6ebc474524697ae276ad847ad0a6b3faa4bcb027e9a4614ad0",
            "destination": "crates/getrandom-0.2.17",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/getrandom/getrandom-0.3.4.crate",
            "sha256": "899def5c37c4fd7b2664648c28120ecec138e4d395b459e5ca34f9cce2dd77fd",
            "destination": "crates/getrandom-0.3.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/getrandom/getrandom-0.4.2.crate",
            "sha256": "0de51e6874e94e7bf76d726fc5d13ba782deca734ff60d5bb2fb2607c7406555",
            "destination": "crates/getrandom-0.4.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/glob/glob-0.3.3.crate",
            "sha256": "0cc23270f6e1808e30a928bdc84dea0b9b4136a8bc82338574f23baf47bbd280",
            "destination": "crates/glob-0.3.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/globset/globset-0.4.18.crate",
            "sha256": "52dfc19153a48bde0cbd630453615c8151bce3a5adfac7a0aebfbf0a1e1f57e3",
            "destination": "crates/globset-0.4.18",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/goblin/goblin-0.10.5.crate",
            "sha256": "983a6aafb3b12d4c41ea78d39e189af4298ce747353945ff5105b54a056e5cd9",
            "destination": "crates/goblin-0.10.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/hashbrown/hashbrown-0.15.5.crate",
            "sha256": "9229cfe53dfd69f0609a49f65461bd93001ea1ef889cd5529dd176593f5338a1",
            "destination": "crates/hashbrown-0.15.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/hashbrown/hashbrown-0.16.1.crate",
            "sha256": "841d1cc9bed7f9236f321df977030373f4a4163ae1a7dbfe1a51a2c1a51d9100",
            "destination": "crates/hashbrown-0.16.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/hashbrown/hashbrown-0.17.0.crate",
            "sha256": "4f467dd6dccf739c208452f8014c75c18bb8301b050ad1cfb27153803edb0f51",
            "destination": "crates/hashbrown-0.17.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/heck/heck-0.5.0.crate",
            "sha256": "2304e00983f87ffb38b55b444b5e3b60a884b5d30c0fca7d82fe33449bbe55ea",
            "destination": "crates/heck-0.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/hermit-abi/hermit-abi-0.5.2.crate",
            "sha256": "fc0fef456e4baa96da950455cd02c081ca953b141298e41db3fc7e36b1da849c",
            "destination": "crates/hermit-abi-0.5.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/hex/hex-0.4.3.crate",
            "sha256": "7f24254aa9a54b5c858eaee2f5bccdb46aaf0e486a595ed5fd8f86ba55232a70",
            "destination": "crates/hex-0.4.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/http/http-1.4.0.crate",
            "sha256": "e3ba2a386d7f85a81f119ad7498ebe444d2e22c2af0b86b069416ace48b3311a",
            "destination": "crates/http-1.4.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/httparse/httparse-1.10.1.crate",
            "sha256": "6dbf3de79e51f3d586ab4cb9d5c3e2c14aa28ed23d180cf89b4df0454a69cc87",
            "destination": "crates/httparse-1.10.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/humantime/humantime-2.3.0.crate",
            "sha256": "135b12329e5e3ce057a9f972339ea52bc954fe1e9358ef27f95e89716fbc5424",
            "destination": "crates/humantime-2.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/humantime-serde/humantime-serde-1.1.1.crate",
            "sha256": "57a3db5ea5923d99402c94e9feb261dc5ee9b4efa158b0315f788cf549cc200c",
            "destination": "crates/humantime-serde-1.1.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/hybrid-array/hybrid-array-0.4.10.crate",
            "sha256": "3944cf8cf766b40e2a1a333ee5e9b563f854d5fa49d6a8ca2764e97c6eddb214",
            "destination": "crates/hybrid-array-0.4.10",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/icu_collections/icu_collections-2.2.0.crate",
            "sha256": "2984d1cd16c883d7935b9e07e44071dca8d917fd52ecc02c04d5fa0b5a3f191c",
            "destination": "crates/icu_collections-2.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/icu_locale_core/icu_locale_core-2.2.0.crate",
            "sha256": "92219b62b3e2b4d88ac5119f8904c10f8f61bf7e95b640d25ba3075e6cac2c29",
            "destination": "crates/icu_locale_core-2.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/icu_normalizer/icu_normalizer-2.2.0.crate",
            "sha256": "c56e5ee99d6e3d33bd91c5d85458b6005a22140021cc324cea84dd0e72cff3b4",
            "destination": "crates/icu_normalizer-2.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/icu_normalizer_data/icu_normalizer_data-2.2.0.crate",
            "sha256": "da3be0ae77ea334f4da67c12f149704f19f81d1adf7c51cf482943e84a2bad38",
            "destination": "crates/icu_normalizer_data-2.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/icu_properties/icu_properties-2.2.0.crate",
            "sha256": "bee3b67d0ea5c2cca5003417989af8996f8604e34fb9ddf96208a033901e70de",
            "destination": "crates/icu_properties-2.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/icu_properties_data/icu_properties_data-2.2.0.crate",
            "sha256": "8e2bbb201e0c04f7b4b3e14382af113e17ba4f63e2c9d2ee626b720cbce54a14",
            "destination": "crates/icu_properties_data-2.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/icu_provider/icu_provider-2.2.0.crate",
            "sha256": "139c4cf31c8b5f33d7e199446eff9c1e02decfc2f0eec2c8d71f65befa45b421",
            "destination": "crates/icu_provider-2.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/id-arena/id-arena-2.3.0.crate",
            "sha256": "3d3067d79b975e8844ca9eb072e16b31c3c1c36928edf9c6789548c524d0d954",
            "destination": "crates/id-arena-2.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/idna/idna-1.1.0.crate",
            "sha256": "3b0875f23caa03898994f6ddc501886a45c7d3d62d04d2d90788d47be1b1e4de",
            "destination": "crates/idna-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/idna_adapter/idna_adapter-1.2.1.crate",
            "sha256": "3acae9609540aa318d1bc588455225fb2085b9ed0c4f6bd0d9d5bcd86f1a0344",
            "destination": "crates/idna_adapter-1.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/ignore/ignore-0.4.25.crate",
            "sha256": "d3d782a365a015e0f5c04902246139249abf769125006fbe7649e2ee88169b4a",
            "destination": "crates/ignore-0.4.25",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/indexmap/indexmap-2.14.0.crate",
            "sha256": "d466e9454f08e4a911e14806c24e16fba1b4c121d1ea474396f396069cf949d9",
            "destination": "crates/indexmap-2.14.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/indicatif/indicatif-0.18.4.crate",
            "sha256": "25470f23803092da7d239834776d653104d551bc4d7eacaf31e6837854b8e9eb",
            "destination": "crates/indicatif-0.18.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/indoc/indoc-2.0.7.crate",
            "sha256": "79cf5c93f93228cf8efb3ba362535fb11199ac548a09ce117c9b1adc3030d706",
            "destination": "crates/indoc-2.0.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/insta/insta-1.47.2.crate",
            "sha256": "7b4a6248eb93a4401ed2f37dfe8ea592d3cf05b7cf4f8efa867b6895af7e094e",
            "destination": "crates/insta-1.47.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/is-terminal/is-terminal-0.4.17.crate",
            "sha256": "3640c1c38b8e4e43584d8df18be5fc6b0aa314ce6ebf51b53313d4306cca8e46",
            "destination": "crates/is-terminal-0.4.17",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/is_terminal_polyfill/is_terminal_polyfill-1.70.2.crate",
            "sha256": "a6cb138bb79a146c1bd460005623e142ef0181e3d0219cb493e02f7d08a35695",
            "destination": "crates/is_terminal_polyfill-1.70.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/itertools/itertools-0.13.0.crate",
            "sha256": "413ee7dfc52ee1a4949ceeb7dbc8a33f2d6c088194d9f922fb8318faf1f01186",
            "destination": "crates/itertools-0.13.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/itertools/itertools-0.14.0.crate",
            "sha256": "2b192c782037fadd9cfa75548310488aabdbf3d2da73885b31bd0abd03351285",
            "destination": "crates/itertools-0.14.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/itoa/itoa-1.0.18.crate",
            "sha256": "8f42a60cbdf9a97f5d2305f08a87dc4e09308d1276d28c869c684d7777685682",
            "destination": "crates/itoa-1.0.18",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/jni/jni-0.21.1.crate",
            "sha256": "1a87aa2bb7d2af34197c04845522473242e1aa17c12f4935d5856491a7fb8c97",
            "destination": "crates/jni-0.21.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/jni-sys/jni-sys-0.3.1.crate",
            "sha256": "41a652e1f9b6e0275df1f15b32661cf0d4b78d4d87ddec5e0c3c20f097433258",
            "destination": "crates/jni-sys-0.3.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/jni-sys/jni-sys-0.4.1.crate",
            "sha256": "c6377a88cb3910bee9b0fa88d4f42e1d2da8e79915598f65fb0c7ee14c878af2",
            "destination": "crates/jni-sys-0.4.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/jni-sys-macros/jni-sys-macros-0.4.1.crate",
            "sha256": "38c0b942f458fe50cdac086d2f946512305e5631e720728f2a61aabcd47a6264",
            "destination": "crates/jni-sys-macros-0.4.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/jobserver/jobserver-0.1.34.crate",
            "sha256": "9afb3de4395d6b3e67a780b6de64b51c978ecf11cb9a462c66be7d4ca9039d33",
            "destination": "crates/jobserver-0.1.34",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/js-sys/js-sys-0.3.95.crate",
            "sha256": "2964e92d1d9dc3364cae4d718d93f227e3abb088e747d92e0395bfdedf1c12ca",
            "destination": "crates/js-sys-0.3.95",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/keyring/keyring-3.6.3.crate",
            "sha256": "eebcc3aff044e5944a8fbaf69eb277d11986064cba30c468730e8b9909fb551c",
            "destination": "crates/keyring-3.6.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/lazy_static/lazy_static-1.5.0.crate",
            "sha256": "bbd2bcb4c963f2ddae06a2efc7e9f3591312473c50c6685e1f298068316e66fe",
            "destination": "crates/lazy_static-1.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/lddtree/lddtree-0.5.0.crate",
            "sha256": "39f71c5bd42adf4ee8e6b24da58c1f00a2817d27f618b169399f5adbf9e74492",
            "destination": "crates/lddtree-0.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/leb128fmt/leb128fmt-0.1.0.crate",
            "sha256": "09edd9e8b54e49e587e4f6295a7d29c3ea94d469cb40ab8ca70b288248a81db2",
            "destination": "crates/leb128fmt-0.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/libbz2-rs-sys/libbz2-rs-sys-0.2.3.crate",
            "sha256": "b3a6a8c165077efc8f3a971534c50ea6a1a18b329ef4a66e897a7e3a1494565f",
            "destination": "crates/libbz2-rs-sys-0.2.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/libc/libc-0.2.189.crate",
            "sha256": "3eaf3ede3fee6db1a4c2ee091bf8a8b4dccdc6d17f656fb07896ee72867612f2",
            "destination": "crates/libc-0.2.189",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/libmimalloc-sys/libmimalloc-sys-0.1.46.crate",
            "sha256": "bc89deee4af0429081d2a518c0431ae068222a5a262a3bc6ff4d8535ec2e02fe",
            "destination": "crates/libmimalloc-sys-0.1.46",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/libredox/libredox-0.1.16.crate",
            "sha256": "e02f3bb43d335493c96bf3fd3a321600bf6bd07ed34bc64118e9293bdffea46c",
            "destination": "crates/libredox-0.1.16",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/linux-keyutils/linux-keyutils-0.2.5.crate",
            "sha256": "83270a18e9f90d0707c41e9f35efada77b64c0e6f3f1810e71c8368a864d5590",
            "destination": "crates/linux-keyutils-0.2.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/linux-raw-sys/linux-raw-sys-0.12.1.crate",
            "sha256": "32a66949e030da00e8c7d4434b251670a91556f4144941d37452769c25d58a53",
            "destination": "crates/linux-raw-sys-0.12.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/litemap/litemap-0.8.2.crate",
            "sha256": "92daf443525c4cce67b150400bc2316076100ce0b3686209eb8cf3c31612e6f0",
            "destination": "crates/litemap-0.8.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/litrs/litrs-1.0.0.crate",
            "sha256": "11d3d7f243d5c5a8b9bb5d6dd2b1602c0cb0b9db1621bafc7ed66e35ff9fe092",
            "destination": "crates/litrs-1.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/lock_api/lock_api-0.4.14.crate",
            "sha256": "224399e74b87b5f3557511d98dff8b14089b3dadafcab6bb93eab67d3aace965",
            "destination": "crates/lock_api-0.4.14",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/log/log-0.4.29.crate",
            "sha256": "5e5032e24019045c762d3c0f28f5b6b8bbf38563a65908389bf7978758920897",
            "destination": "crates/log-0.4.29",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/lzma-rust2/lzma-rust2-0.16.2.crate",
            "sha256": "47bb1e988e6fb779cf720ad431242d3f03167c1b3f2b1aae7f1a94b2495b36ae",
            "destination": "crates/lzma-rust2-0.16.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/lzma-sys/lzma-sys-0.1.20.crate",
            "sha256": "5fda04ab3764e6cde78b9974eec4f779acaba7c4e84b36eca3cf77c581b85d27",
            "destination": "crates/lzma-sys-0.1.20",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/lzxd/lzxd-0.2.6.crate",
            "sha256": "7b29dffab797218e12e4df08ef5d15ab9efca2504038b1b32b9b32fc844b39c9",
            "destination": "crates/lzxd-0.2.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/mailparse/mailparse-0.16.1.crate",
            "sha256": "60819a97ddcb831a5614eb3b0174f3620e793e97e09195a395bfa948fd68ed2f",
            "destination": "crates/mailparse-0.16.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/matchers/matchers-0.2.0.crate",
            "sha256": "d1525a2a28c7f4fa0fc98bb91ae755d1e2d1505079e05539e35bc876b5d65ae9",
            "destination": "crates/matchers-0.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/memchr/memchr-2.8.0.crate",
            "sha256": "f8ca58f447f06ed17d5fc4043ce1b10dd205e060fb3ce5b979b8ed8e59ff3f79",
            "destination": "crates/memchr-2.8.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/memmap2/memmap2-0.9.11.crate",
            "sha256": "d1219ed1b7f229ee7104d281dd01d6802fe28bb6e95d292942c4daacdeb798c0",
            "destination": "crates/memmap2-0.9.11",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/memo-map/memo-map-0.3.3.crate",
            "sha256": "38d1115007560874e373613744c6fba374c17688327a71c1476d1a5954cc857b",
            "destination": "crates/memo-map-0.3.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/mimalloc/mimalloc-0.1.49.crate",
            "sha256": "aca3c01a711f395b4257b81674c0e90e8dd1f1e62c4b7db45f684cc7a4fcb18a",
            "destination": "crates/mimalloc-0.1.49",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/mime/mime-0.3.17.crate",
            "sha256": "6877bb514081ee2a7ff5ef9de3281f14a4dd4bceac4c09388074a6b5df8a139a",
            "destination": "crates/mime-0.3.17",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/mime_guess/mime_guess-2.0.5.crate",
            "sha256": "f7c44f8e672c00fe5308fa235f821cb4198414e1c77935c1ab6948d3fd78550e",
            "destination": "crates/mime_guess-2.0.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/minijinja/minijinja-2.19.0.crate",
            "sha256": "805bfd7352166bae857ee569628b52bcd85a1cecf7810861ebceb1686b72b75d",
            "destination": "crates/minijinja-2.19.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/miniz_oxide/miniz_oxide-0.8.9.crate",
            "sha256": "1fa76a2c86f704bdb222d66965fb3d63269ce38518b83cb0575fca855ebb6316",
            "destination": "crates/miniz_oxide-0.8.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/msi/msi-0.10.0.crate",
            "sha256": "b0325f8473ef1f5c38ee42345e2cd1678299cbbfa169d1776654a2a682867420",
            "destination": "crates/msi-0.10.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/native-tls/native-tls-0.2.18.crate",
            "sha256": "465500e14ea162429d264d44189adc38b199b62b1c21eea9f69e4b73cb03bbf2",
            "destination": "crates/native-tls-0.2.18",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/nix/nix-0.31.2.crate",
            "sha256": "5d6d0705320c1e6ba1d912b5e37cf18071b6c2e9b7fa8215a1e8a7651966f5d3",
            "destination": "crates/nix-0.31.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/nom/nom-8.0.0.crate",
            "sha256": "df9761775871bdef83bee530e60050f7e54b1105350d6884eb0fb4f46c2f9405",
            "destination": "crates/nom-8.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/normalize-line-endings/normalize-line-endings-0.3.0.crate",
            "sha256": "61807f77802ff30975e01f4f071c8ba10c022052f98b3294119f3e615d13e5be",
            "destination": "crates/normalize-line-endings-0.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/normpath/normpath-1.5.0.crate",
            "sha256": "bf23ab2b905654b4cb177e30b629937b3868311d4e1cba859f899c041046e69b",
            "destination": "crates/normpath-1.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/nu-ansi-term/nu-ansi-term-0.50.3.crate",
            "sha256": "7957b9740744892f114936ab4a57b3f487491bbeafaf8083688b16841a4240e5",
            "destination": "crates/nu-ansi-term-0.50.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/num-conv/num-conv-0.2.1.crate",
            "sha256": "c6673768db2d862beb9b39a78fdcb1a69439615d5794a1be50caa9bc92c81967",
            "destination": "crates/num-conv-0.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/num-traits/num-traits-0.2.19.crate",
            "sha256": "071dfc062690e90b734c0b2273ce72ad0ffa95f0c74596bc250dcfd960262841",
            "destination": "crates/num-traits-0.2.19",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/object/object-0.37.3.crate",
            "sha256": "ff76201f031d8863c38aa7f905eca4f53abbfa15f609db4277d44cd8938f33fe",
            "destination": "crates/object-0.37.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/object/object-0.38.1.crate",
            "sha256": "271638cd5fa9cca89c4c304675ca658efc4e64a66c716b7cfe1afb4b9611dbbc",
            "destination": "crates/object-0.38.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/once_cell/once_cell-1.21.4.crate",
            "sha256": "9f7c3e4beb33f85d45ae3e3a1792185706c8e16d043238c593331cc7cd313b50",
            "destination": "crates/once_cell-1.21.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/once_cell_polyfill/once_cell_polyfill-1.70.2.crate",
            "sha256": "384b8ab6d37215f3c5301a95a4accb5d64aa607f1fcb26a11b5303878451b4fe",
            "destination": "crates/once_cell_polyfill-1.70.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/openssl/openssl-0.10.80.crate",
            "sha256": "a45fa2aa886c42762255da344f0a0d313e254066c46aad76f300c3d3da62d967",
            "destination": "crates/openssl-0.10.80",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/openssl-macros/openssl-macros-0.1.1.crate",
            "sha256": "a948666b637a0f465e8564c73e89d4dde00d72d4d473cc972f390fc3dcee7d9c",
            "destination": "crates/openssl-macros-0.1.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/openssl-probe/openssl-probe-0.2.1.crate",
            "sha256": "7c87def4c32ab89d880effc9e097653c8da5d6ef28e6b539d313baaacfbafcbe",
            "destination": "crates/openssl-probe-0.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/openssl-sys/openssl-sys-0.9.116.crate",
            "sha256": "f28a22dc7140cda5f096e5e7724a6962ca81a7f8bfd2979f9b18c11af56318c4",
            "destination": "crates/openssl-sys-0.9.116",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/option-ext/option-ext-0.2.0.crate",
            "sha256": "04744f49eae99ab78e0d5c0b603ab218f515ea8cfe5a456d7629ad883a3b6e7d",
            "destination": "crates/option-ext-0.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/ordered-float/ordered-float-5.3.0.crate",
            "sha256": "b7d950ca161dc355eaf28f82b11345ed76c6e1f6eb1f4f4479e0323b9e2fbd0e",
            "destination": "crates/ordered-float-5.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/os_pipe/os_pipe-1.2.3.crate",
            "sha256": "7d8fae84b431384b68627d0f9b3b1245fcf9f46f6c0e3dc902e9dce64edd1967",
            "destination": "crates/os_pipe-1.2.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/parking_lot/parking_lot-0.12.5.crate",
            "sha256": "93857453250e3077bd71ff98b6a65ea6621a19bb0f559a85248955ac12c45a1a",
            "destination": "crates/parking_lot-0.12.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/parking_lot_core/parking_lot_core-0.9.12.crate",
            "sha256": "2621685985a2ebf1c516881c026032ac7deafcda1a2c9b7850dc81e3dfcb64c1",
            "destination": "crates/parking_lot_core-0.9.12",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/paste/paste-1.0.15.crate",
            "sha256": "57c0d7b74b563b49d38dae00a0c37d4d6de9b432382b2892f0574ddcae73fd0a",
            "destination": "crates/paste-1.0.15",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/path-slash/path-slash-0.2.1.crate",
            "sha256": "1e91099d4268b0e11973f036e885d652fb0b21fedcf69738c627f94db6a44f42",
            "destination": "crates/path-slash-0.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pathdiff/pathdiff-0.2.3.crate",
            "sha256": "df94ce210e5bc13cb6651479fa48d14f601d9858cfe0467f43ae157023b938d3",
            "destination": "crates/pathdiff-0.2.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pem-rfc7468/pem-rfc7468-1.0.0.crate",
            "sha256": "a6305423e0e7738146434843d1694d621cce767262b2a86910beab705e4493d9",
            "destination": "crates/pem-rfc7468-1.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pep440_rs/pep440_rs-0.7.3.crate",
            "sha256": "31095ca1f396e3de32745f42b20deef7bc09077f918b085307e8eab6ddd8fb9c",
            "destination": "crates/pep440_rs-0.7.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pep508_rs/pep508_rs-0.9.2.crate",
            "sha256": "faee7227064121fcadcd2ff788ea26f0d8f2bd23a0574da11eca23bc935bcc05",
            "destination": "crates/pep508_rs-0.9.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/percent-encoding/percent-encoding-2.3.2.crate",
            "sha256": "9b4f627cb1b25917193a259e49bdad08f671f8d9708acfd5fe0a8c1455d87220",
            "destination": "crates/percent-encoding-2.3.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/phf/phf-0.11.3.crate",
            "sha256": "1fd6780a80ae0c52cc120a26a1a42c1ae51b247a253e4e06113d23d2c2edd078",
            "destination": "crates/phf-0.11.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/phf_generator/phf_generator-0.11.3.crate",
            "sha256": "3c80231409c20246a13fddb31776fb942c38553c51e871f8cbd687a4cfb5843d",
            "destination": "crates/phf_generator-0.11.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/phf_macros/phf_macros-0.11.3.crate",
            "sha256": "f84ac04429c13a7ff43785d75ad27569f2951ce0ffd30a3321230db2fc727216",
            "destination": "crates/phf_macros-0.11.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/phf_shared/phf_shared-0.11.3.crate",
            "sha256": "67eabc2ef2a60eb7faa00097bd1ffdb5bd28e62bf39990626a582201b7a754e5",
            "destination": "crates/phf_shared-0.11.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pin-project-lite/pin-project-lite-0.2.17.crate",
            "sha256": "a89322df9ebe1c1578d689c92318e070967d1042b512afbe49518723f4e6d5cd",
            "destination": "crates/pin-project-lite-0.2.17",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pkg-config/pkg-config-0.3.33.crate",
            "sha256": "19f132c84eca552bf34cab8ec81f1c1dcc229b811638f9d283dceabe58c5569e",
            "destination": "crates/pkg-config-0.3.33",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/plain/plain-0.2.3.crate",
            "sha256": "b4596b6d070b27117e987119b4dac604f3c58cfb0b191112e24771b2faeac1a6",
            "destination": "crates/plain-0.2.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/platform-info/platform-info-2.1.0.crate",
            "sha256": "9368d62437c8cbb7c31ee37fd8c08a7d390e09a3ff75698a674953f46705ffcb",
            "destination": "crates/platform-info-2.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/portable-atomic/portable-atomic-1.13.1.crate",
            "sha256": "c33a9471896f1c69cecef8d20cbe2f7accd12527ce60845ff44c153bb2a21b49",
            "destination": "crates/portable-atomic-1.13.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/potential_utf/potential_utf-0.1.5.crate",
            "sha256": "0103b1cef7ec0cf76490e969665504990193874ea05c85ff9bab8b911d0a0564",
            "destination": "crates/potential_utf-0.1.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/powerfmt/powerfmt-0.2.0.crate",
            "sha256": "439ee305def115ba05938db6eb1644ff94165c5ab5e9420d1c1bcedbba909391",
            "destination": "crates/powerfmt-0.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pretty_assertions/pretty_assertions-1.4.1.crate",
            "sha256": "3ae130e2f271fbc2ac3a40fb1d07180839cdbbe443c7a27e1e3c13c5cac0116d",
            "destination": "crates/pretty_assertions-1.4.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/prettyplease/prettyplease-0.2.37.crate",
            "sha256": "479ca8adacdd7ce8f1fb39ce9ecccbfe93a3f1344b3d0d97f20bc0196208f62b",
            "destination": "crates/prettyplease-0.2.37",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/proc-macro-crate/proc-macro-crate-3.5.0.crate",
            "sha256": "e67ba7e9b2b56446f1d419b1d807906278ffa1a658a8a5d8a39dcb1f5a78614f",
            "destination": "crates/proc-macro-crate-3.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/proc-macro2/proc-macro2-1.0.106.crate",
            "sha256": "8fd00f0bb2e90d81d1044c2b32617f68fcb9fa3bb7640c23e9c748e53fb30934",
            "destination": "crates/proc-macro2-1.0.106",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/psm/psm-0.1.30.crate",
            "sha256": "3852766467df634d74f0b2d7819bf8dc483a0eb2e3b0f50f756f9cfe8b0d18d8",
            "destination": "crates/psm-0.1.30",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/purl/purl-0.1.6.crate",
            "sha256": "60ebe4262ae91ddd28c8721111a0a6e9e58860e211fc92116c4bb85c98fd96ad",
            "destination": "crates/purl-0.1.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pyo3-introspection/pyo3-introspection-0.29.0.crate",
            "sha256": "7775fcc875acdce3872dcb91a4b7bd155ffba6e0ea8be88b8caab7d0b34539a6",
            "destination": "crates/pyo3-introspection-0.29.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/pyproject-toml/pyproject-toml-0.13.7.crate",
            "sha256": "f6d755483ad14b49e76713b52285235461a5b4f73f17612353e11a5de36a5fd2",
            "destination": "crates/pyproject-toml-0.13.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/python-pkginfo/python-pkginfo-0.6.8.crate",
            "sha256": "229fe47647d6602b9b0934b21fab8aece1c5a5aeb0a934196a14355fec656623",
            "destination": "crates/python-pkginfo-0.6.8",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/quote/quote-1.0.45.crate",
            "sha256": "41f2619966050689382d2b44f664f4bc593e129785a36d6ee376ddf37259b924",
            "destination": "crates/quote-1.0.45",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/quoted_printable/quoted_printable-0.5.2.crate",
            "sha256": "478e0585659a122aa407eb7e3c0e1fa51b1d8a870038bd29f0cf4a8551eea972",
            "destination": "crates/quoted_printable-0.5.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/r-efi/r-efi-5.3.0.crate",
            "sha256": "69cdb34c158ceb288df11e18b4bd39de994f6657d83847bdffdbd7f346754b0f",
            "destination": "crates/r-efi-5.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/r-efi/r-efi-6.0.0.crate",
            "sha256": "f8dcc9c7d52a811697d2151c701e0d08956f92b0e24136cf4cf27b57a6a0d9bf",
            "destination": "crates/r-efi-6.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rand/rand-0.8.6.crate",
            "sha256": "5ca0ecfa931c29007047d1bc58e623ab12e5590e8c7cc53200d5202b69266d8a",
            "destination": "crates/rand-0.8.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rand_core/rand_core-0.6.4.crate",
            "sha256": "ec0be4795e2f6a28069bec0b5ff3e2ac9bafc99e6a9a7dc3547996c5c816922c",
            "destination": "crates/rand_core-0.6.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rayon/rayon-1.12.0.crate",
            "sha256": "fb39b166781f92d482534ef4b4b1b2568f42613b53e5b6c160e24cfbfa30926d",
            "destination": "crates/rayon-1.12.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rayon-core/rayon-core-1.13.0.crate",
            "sha256": "22e18b0f0062d30d4230b2e85ff77fdfe4326feb054b9783a3460d8435c8ab91",
            "destination": "crates/rayon-core-1.13.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/redox_syscall/redox_syscall-0.5.18.crate",
            "sha256": "ed2bf2547551a7053d6fdfafda3f938979645c44812fbfcda098faae3f1a362d",
            "destination": "crates/redox_syscall-0.5.18",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/redox_syscall/redox_syscall-0.7.4.crate",
            "sha256": "f450ad9c3b1da563fb6948a8e0fb0fb9269711c9c73d9ea1de5058c79c8d643a",
            "destination": "crates/redox_syscall-0.7.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/redox_users/redox_users-0.5.2.crate",
            "sha256": "a4e608c6638b9c18977b00b475ac1f28d14e84b27d8d42f70e0bf1e3dec127ac",
            "destination": "crates/redox_users-0.5.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/ref-cast/ref-cast-1.0.25.crate",
            "sha256": "f354300ae66f76f1c85c5f84693f0ce81d747e2c3f21a45fef496d89c960bf7d",
            "destination": "crates/ref-cast-1.0.25",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/ref-cast-impl/ref-cast-impl-1.0.25.crate",
            "sha256": "b7186006dcb21920990093f30e3dea63b7d6e977bf1256be20c3563a5db070da",
            "destination": "crates/ref-cast-impl-1.0.25",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/reflink-copy/reflink-copy-0.1.29.crate",
            "sha256": "13362233b147e57674c37b802d216b7c5e3dcccbed8967c84f0d8d223868ae27",
            "destination": "crates/reflink-copy-0.1.29",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/regex/regex-1.12.3.crate",
            "sha256": "e10754a14b9137dd7b1e3e5b0493cc9171fdd105e0ab477f51b72e7f3ac0e276",
            "destination": "crates/regex-1.12.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/regex-automata/regex-automata-0.3.9.crate",
            "sha256": "59b23e92ee4318893fa3fe3e6fb365258efbfe6ac6ab30f090cdcbb7aa37efa9",
            "destination": "crates/regex-automata-0.3.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/regex-automata/regex-automata-0.4.14.crate",
            "sha256": "6e1dd4122fc1595e8162618945476892eefca7b88c52820e74af6262213cae8f",
            "destination": "crates/regex-automata-0.4.14",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/regex-syntax/regex-syntax-0.7.5.crate",
            "sha256": "dbb5fb1acd8a1a18b3dd5be62d25485eb770e05afb408a9627d14d451bae12da",
            "destination": "crates/regex-syntax-0.7.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/regex-syntax/regex-syntax-0.8.10.crate",
            "sha256": "dc897dd8d9e8bd1ed8cdad82b5966c3e0ecae09fb1907d58efaa013543185d0a",
            "destination": "crates/regex-syntax-0.8.10",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/relative-path/relative-path-1.9.3.crate",
            "sha256": "ba39f3699c378cd8970968dcbff9c43159ea4cfbd88d43c00b22f2ef10a435d2",
            "destination": "crates/relative-path-1.9.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rfc2047-decoder/rfc2047-decoder-1.1.0.crate",
            "sha256": "504ea008279c473dfeafce327fa26bf8825463cfcc06ef82f866187e81334d16",
            "destination": "crates/rfc2047-decoder-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/ring/ring-0.17.14.crate",
            "sha256": "a4689e6c2294d81e88dc6261c768b63bc4fcdb852be6d1352498b114f61383b7",
            "destination": "crates/ring-0.17.14",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rstest/rstest-0.26.1.crate",
            "sha256": "f5a3193c063baaa2a95a33f03035c8a72b83d97a54916055ba22d35ed3839d49",
            "destination": "crates/rstest-0.26.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rstest_macros/rstest_macros-0.26.1.crate",
            "sha256": "9c845311f0ff7951c5506121a9ad75aec44d083c31583b2ea5a30bcb0b0abba0",
            "destination": "crates/rstest_macros-0.26.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustc-hash/rustc-hash-2.1.2.crate",
            "sha256": "94300abf3f1ae2e2b8ffb7b58043de3d399c73fa6f4b73826402a5c457614dbe",
            "destination": "crates/rustc-hash-2.1.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustc_version/rustc_version-0.4.1.crate",
            "sha256": "cfcb3a22ef46e85b45de6ee7e79d063319ebb6594faafcf1c225ea92ab6e9b92",
            "destination": "crates/rustc_version-0.4.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustflags/rustflags-0.1.7.crate",
            "sha256": "a39e0e9135d7a7208ee80aa4e3e4b88f0f5ad7be92153ed70686c38a03db2e63",
            "destination": "crates/rustflags-0.1.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustix/rustix-1.1.4.crate",
            "sha256": "b6fe4565b9518b83ef4f91bb47ce29620ca828bd32cb7e408f0062e9930ba190",
            "destination": "crates/rustix-1.1.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustls/rustls-0.23.38.crate",
            "sha256": "69f9466fb2c14ea04357e91413efb882e2a6d4a406e625449bc0a5d360d53a21",
            "destination": "crates/rustls-0.23.38",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustls-native-certs/rustls-native-certs-0.8.3.crate",
            "sha256": "612460d5f7bea540c490b2b6395d8e34a953e52b491accd6c86c8164c5932a63",
            "destination": "crates/rustls-native-certs-0.8.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustls-pki-types/rustls-pki-types-1.14.0.crate",
            "sha256": "be040f8b0a225e40375822a563fa9524378b9d63112f53e19ffff34df5d33fdd",
            "destination": "crates/rustls-pki-types-1.14.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustls-platform-verifier/rustls-platform-verifier-0.6.2.crate",
            "sha256": "1d99feebc72bae7ab76ba994bb5e121b8d83d910ca40b36e0921f53becc41784",
            "destination": "crates/rustls-platform-verifier-0.6.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustls-platform-verifier-android/rustls-platform-verifier-android-0.1.1.crate",
            "sha256": "f87165f0995f63a9fbeea62b64d10b4d9d8e78ec6d7d51fb2125fda7bb36788f",
            "destination": "crates/rustls-platform-verifier-android-0.1.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustls-webpki/rustls-webpki-0.103.13.crate",
            "sha256": "61c429a8649f110dddef65e2a5ad240f747e85f7758a6bccc7e5777bd33f756e",
            "destination": "crates/rustls-webpki-0.103.13",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/rustversion/rustversion-1.0.22.crate",
            "sha256": "b39cdef0fa800fc44525c84ccb54a029961a8215f9619753635a9c0d2538d46d",
            "destination": "crates/rustversion-1.0.22",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/ruzstd/ruzstd-0.8.2.crate",
            "sha256": "e5ff0cc5e135c8870a775d3320910cd9b564ec036b4dc0b8741629020be63f01",
            "destination": "crates/ruzstd-0.8.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/same-file/same-file-1.0.6.crate",
            "sha256": "93fc1dc3aaa9bfed95e02e6eadabb4baf7e3078b0bd1b4d7b6b0b68378900502",
            "destination": "crates/same-file-1.0.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/scc/scc-2.4.0.crate",
            "sha256": "46e6f046b7fef48e2660c57ed794263155d713de679057f2d0c169bfc6e756cc",
            "destination": "crates/scc-2.4.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/schannel/schannel-0.1.29.crate",
            "sha256": "91c1b7e4904c873ef0710c1f407dde2e6287de2bebc1bbbf7d430bb7cbffd939",
            "destination": "crates/schannel-0.1.29",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/schemars/schemars-1.2.1.crate",
            "sha256": "a2b42f36aa1cd011945615b92222f6bf73c599a102a300334cd7f8dbeec726cc",
            "destination": "crates/schemars-1.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/schemars_derive/schemars_derive-1.2.1.crate",
            "sha256": "7d115b50f4aaeea07e79c1912f645c7513d81715d0420f8bc77a18c6260b307f",
            "destination": "crates/schemars_derive-1.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/scopeguard/scopeguard-1.2.0.crate",
            "sha256": "94143f37725109f92c262ed2cf5e59bce7498c01bcc1502d7b9afe439a4e9f49",
            "destination": "crates/scopeguard-1.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/scroll/scroll-0.13.0.crate",
            "sha256": "c1257cd4248b4132760d6524d6dda4e053bc648c9070b960929bf50cfb1e7add",
            "destination": "crates/scroll-0.13.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/scroll_derive/scroll_derive-0.13.1.crate",
            "sha256": "ed76efe62313ab6610570951494bdaa81568026e0318eaa55f167de70eeea67d",
            "destination": "crates/scroll_derive-0.13.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/sdd/sdd-3.0.10.crate",
            "sha256": "490dcfcbfef26be6800d11870ff2df8774fa6e86d047e3e8c8a76b25655e41ca",
            "destination": "crates/sdd-3.0.10",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/security-framework/security-framework-2.11.1.crate",
            "sha256": "897b2245f0b511c87893af39b033e5ca9cce68824c4d7e7630b5a1d339658d02",
            "destination": "crates/security-framework-2.11.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/security-framework/security-framework-3.7.0.crate",
            "sha256": "b7f4bc775c73d9a02cde8bf7b2ec4c9d12743edf609006c7facc23998404cd1d",
            "destination": "crates/security-framework-3.7.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/security-framework-sys/security-framework-sys-2.17.0.crate",
            "sha256": "6ce2691df843ecc5d231c0b14ece2acc3efb62c0a398c7e1d875f3983ce020e3",
            "destination": "crates/security-framework-sys-2.17.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/semver/semver-1.0.28.crate",
            "sha256": "8a7852d02fc848982e0c167ef163aaff9cd91dc640ba85e263cb1ce46fae51cd",
            "destination": "crates/semver-1.0.28",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/serde/serde-1.0.228.crate",
            "sha256": "9a8e94ea7f378bd32cbbd37198a4a91436180c5bb472411e48b5ec2e2124ae9e",
            "destination": "crates/serde-1.0.228",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/serde_core/serde_core-1.0.228.crate",
            "sha256": "41d385c7d4ca58e59fc732af25c3983b67ac852c1a25000afe1175de458b67ad",
            "destination": "crates/serde_core-1.0.228",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/serde_derive/serde_derive-1.0.228.crate",
            "sha256": "d540f220d3187173da220f885ab66608367b6574e925011a9353e4badda91d79",
            "destination": "crates/serde_derive-1.0.228",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/serde_derive_internals/serde_derive_internals-0.29.1.crate",
            "sha256": "18d26a20a969b9e3fdf2fc2d9f21eda6c40e2de84c9408bb5d3b05d499aae711",
            "destination": "crates/serde_derive_internals-0.29.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/serde_json/serde_json-1.0.151.crate",
            "sha256": "c841b55ecdae098c80dcae9cf767f6f8a0c2cdb3416bbef72181df4d0fe73f14",
            "destination": "crates/serde_json-1.0.151",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/serde_spanned/serde_spanned-0.6.9.crate",
            "sha256": "bf41e0cfaf7226dca15e8197172c295a782857fcb97fad1808a166870dee75a3",
            "destination": "crates/serde_spanned-0.6.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/serde_spanned/serde_spanned-1.1.1.crate",
            "sha256": "6662b5879511e06e8999a8a235d848113e942c9124f211511b16466ee2995f26",
            "destination": "crates/serde_spanned-1.1.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/serial_test/serial_test-3.4.0.crate",
            "sha256": "911bd979bf1070a3f3aa7b691a3b3e9968f339ceeec89e08c280a8a22207a32f",
            "destination": "crates/serial_test-3.4.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/serial_test_derive/serial_test_derive-3.4.0.crate",
            "sha256": "0a7d91949b85b0d2fb687445e448b40d322b6b3e4af6b44a29b21d9a5f33e6d9",
            "destination": "crates/serial_test_derive-3.4.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/sha2/sha2-0.10.9.crate",
            "sha256": "a7507d819769d01a365ab707794a4084392c824f54a7a6a7862f8c3d0892b283",
            "destination": "crates/sha2-0.10.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/sha2/sha2-0.11.0.crate",
            "sha256": "446ba717509524cb3f22f17ecc096f10f4822d76ab5c0b9822c5f9c284e825f4",
            "destination": "crates/sha2-0.11.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/sharded-slab/sharded-slab-0.1.7.crate",
            "sha256": "f40ca3c46823713e0d4209592e8d6e826aa57e928f09752619fc696c499637f6",
            "destination": "crates/sharded-slab-0.1.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/shell-words/shell-words-1.1.1.crate",
            "sha256": "dc6fe69c597f9c37bfeeeeeb33da3530379845f10be461a66d16d03eca2ded77",
            "destination": "crates/shell-words-1.1.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/shlex/shlex-1.3.0.crate",
            "sha256": "0fda2ff0d084019ba4d7c6f371c95d8fd75ce3524c3cb8fb653a3023f6323e64",
            "destination": "crates/shlex-1.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/simd-adler32/simd-adler32-0.3.9.crate",
            "sha256": "703d5c7ef118737c72f1af64ad2f6f8c5e1921f818cdcb97b8fe6fc69bf66214",
            "destination": "crates/simd-adler32-0.3.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/similar/similar-2.7.0.crate",
            "sha256": "bbbb5d9659141646ae647b42fe094daf6c6192d1620870b449d9557f748b2daa",
            "destination": "crates/similar-2.7.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/siphasher/siphasher-1.0.2.crate",
            "sha256": "b2aa850e253778c88a04c3d7323b043aeda9d3e30d5971937c1855769763678e",
            "destination": "crates/siphasher-1.0.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/slab/slab-0.4.12.crate",
            "sha256": "0c790de23124f9ab44544d7ac05d60440adc586479ce501c1d6d7da3cd8c9cf5",
            "destination": "crates/slab-0.4.12",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/smallvec/smallvec-1.15.1.crate",
            "sha256": "67b1b7a3b5fe4f1376887184045fcf45c69e92af734b7aaddc05fb777b6fbd03",
            "destination": "crates/smallvec-1.15.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/smawk/smawk-0.3.2.crate",
            "sha256": "b7c388c1b5e93756d0c740965c41e8822f866621d41acbdf6336a6a168f8840c",
            "destination": "crates/smawk-0.3.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/snapbox/snapbox-1.2.1.crate",
            "sha256": "f92ac911648d788a6435401d9b4803959039d4de9919fdabdb415a8bebd027be",
            "destination": "crates/snapbox-1.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/snapbox-macros/snapbox-macros-1.1.0.crate",
            "sha256": "ed4a172e483585ebbc7c7f7d1705ca7e3f94f606ed78caa14805673189fd5455",
            "destination": "crates/snapbox-macros-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/socks/socks-0.3.4.crate",
            "sha256": "f0c3dbbd9ae980613c6dd8e28a9407b50509d3803b57624d5dfe8315218cd58b",
            "destination": "crates/socks-0.3.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/spdx/spdx-0.13.4.crate",
            "sha256": "a8da593e30beb790fc9424502eb898320b44e5eb30367dbda1c1edde8e2f32d7",
            "destination": "crates/spdx-0.13.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/stable_deref_trait/stable_deref_trait-1.2.1.crate",
            "sha256": "6ce2be8dc25455e1f91df71bfa12ad37d7af1092ae736f3a6cd0e37bc7810596",
            "destination": "crates/stable_deref_trait-1.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/stacker/stacker-0.1.23.crate",
            "sha256": "08d74a23609d509411d10e2176dc2a4346e3b4aea2e7b1869f19fdedbc71c013",
            "destination": "crates/stacker-0.1.23",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/strsim/strsim-0.11.1.crate",
            "sha256": "7da8b5736845d9f2fcb837ea5d9e2628564b3b043a70948a3f0b778838c5fb4f",
            "destination": "crates/strsim-0.11.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/strum/strum-0.28.0.crate",
            "sha256": "9628de9b8791db39ceda2b119bbe13134770b56c138ec1d3af810d045c04f9bd",
            "destination": "crates/strum-0.28.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/strum_macros/strum_macros-0.28.0.crate",
            "sha256": "ab85eea0270ee17587ed4156089e10b9e6880ee688791d45a905f5b1ca36f664",
            "destination": "crates/strum_macros-0.28.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/subtle/subtle-2.6.1.crate",
            "sha256": "13c2bddecc57b384dee18652358fb23172facb8a2c51ccc10d74c157bdea3292",
            "destination": "crates/subtle-2.6.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/syn/syn-2.0.117.crate",
            "sha256": "e665b8803e7b1d2a727f4023456bbbbe74da67099c585258af0ad9c5013b9b99",
            "destination": "crates/syn-2.0.117",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/synstructure/synstructure-0.13.2.crate",
            "sha256": "728a70f3dbaf5bab7f0c4b1ac8d7ae5ea60a4b5549c8a5914361c99147a709d2",
            "destination": "crates/synstructure-0.13.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/tar/tar-0.4.46.crate",
            "sha256": "3f6221d9a6003c78398e3b239969f352578258df48c8eb051caadae0015bc840",
            "destination": "crates/tar-0.4.46",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/target-lexicon/target-lexicon-0.13.5.crate",
            "sha256": "adb6935a6f5c20170eeceb1a3835a49e12e19d792f6dd344ccc76a985ca5a6ca",
            "destination": "crates/target-lexicon-0.13.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/tempfile/tempfile-3.27.0.crate",
            "sha256": "32497e9a4c7b38532efcdebeef879707aa9f794296a4f0244f6f69e9bc8574bd",
            "destination": "crates/tempfile-3.27.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/termcolor/termcolor-1.4.1.crate",
            "sha256": "06794f8f6c5c898b3275aebefa6b8a1cb24cd2c6c79397ab15774837a0bc5755",
            "destination": "crates/termcolor-1.4.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/terminal_size/terminal_size-0.4.4.crate",
            "sha256": "230a1b821ccbd75b185820a1f1ff7b14d21da1e442e22c0863ea5f08771a8874",
            "destination": "crates/terminal_size-0.4.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/textwrap/textwrap-0.16.2.crate",
            "sha256": "c13547615a44dc9c452a8a534638acdf07120d4b6847c8178705da06306a3057",
            "destination": "crates/textwrap-0.16.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/thiserror/thiserror-1.0.69.crate",
            "sha256": "b6aaf5339b578ea85b50e080feb250a3e8ae8cfcdff9a461c9ec2904bc923f52",
            "destination": "crates/thiserror-1.0.69",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/thiserror/thiserror-2.0.18.crate",
            "sha256": "4288b5bcbc7920c07a1149a35cf9590a2aa808e0bc1eafaade0b80947865fbc4",
            "destination": "crates/thiserror-2.0.18",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/thiserror-impl/thiserror-impl-1.0.69.crate",
            "sha256": "4fee6c4efc90059e10f81e6d42c60a18f76588c3d74cb83a0b242a2b6c7504c1",
            "destination": "crates/thiserror-impl-1.0.69",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/thiserror-impl/thiserror-impl-2.0.18.crate",
            "sha256": "ebc4ee7f67670e9b64d05fa4253e753e016c6c95ff35b89b7941d6b856dec1d5",
            "destination": "crates/thiserror-impl-2.0.18",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/thread_local/thread_local-1.1.9.crate",
            "sha256": "f60246a4944f24f6e018aa17cdeffb7818b76356965d03b07d6a9886e8962185",
            "destination": "crates/thread_local-1.1.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/time/time-0.3.47.crate",
            "sha256": "743bd48c283afc0388f9b8827b976905fb217ad9e647fae3a379a9283c4def2c",
            "destination": "crates/time-0.3.47",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/time-core/time-core-0.1.8.crate",
            "sha256": "7694e1cfe791f8d31026952abf09c69ca6f6fa4e1a1229e18988f06a04a12dca",
            "destination": "crates/time-core-0.1.8",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/time-macros/time-macros-0.2.27.crate",
            "sha256": "2e70e4c5a0e0a8a4823ad65dfe1a6930e4f4d756dcd9dd7939022b5e8c501215",
            "destination": "crates/time-macros-0.2.27",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/tinystr/tinystr-0.8.3.crate",
            "sha256": "c8323304221c2a851516f22236c5722a72eaa19749016521d6dff0824447d96d",
            "destination": "crates/tinystr-0.8.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml/toml-0.8.23.crate",
            "sha256": "dc1beb996b9d83529a9e75c17a1686767d148d70663143c7854d8b4a09ced362",
            "destination": "crates/toml-0.8.23",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml/toml-0.9.12+spec-1.1.0.crate",
            "sha256": "cf92845e79fc2e2def6a5d828f0801e29a2f8acc037becc5ab08595c7d5e9863",
            "destination": "crates/toml-0.9.12+spec-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml/toml-1.1.2+spec-1.1.0.crate",
            "sha256": "81f3d15e84cbcd896376e6730314d59fb5a87f31e4b038454184435cd57defee",
            "destination": "crates/toml-1.1.2+spec-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml_datetime/toml_datetime-0.6.11.crate",
            "sha256": "22cddaf88f4fbc13c51aebbf5f8eceb5c7c5a9da2ac40a13519eb5b0a0e8f11c",
            "destination": "crates/toml_datetime-0.6.11",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml_datetime/toml_datetime-0.7.5+spec-1.1.0.crate",
            "sha256": "92e1cfed4a3038bc5a127e35a2d360f145e1f4b971b551a2ba5fd7aedf7e1347",
            "destination": "crates/toml_datetime-0.7.5+spec-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml_datetime/toml_datetime-1.1.1+spec-1.1.0.crate",
            "sha256": "3165f65f62e28e0115a00b2ebdd37eb6f3b641855f9d636d3cd4103767159ad7",
            "destination": "crates/toml_datetime-1.1.1+spec-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml_edit/toml_edit-0.22.27.crate",
            "sha256": "41fe8c660ae4257887cf66394862d21dbca4a6ddd26f04a3560410406a2f819a",
            "destination": "crates/toml_edit-0.22.27",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml_edit/toml_edit-0.25.11+spec-1.1.0.crate",
            "sha256": "0b59c4d22ed448339746c59b905d24568fcbb3ab65a500494f7b8c3e97739f2b",
            "destination": "crates/toml_edit-0.25.11+spec-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml_parser/toml_parser-1.1.2+spec-1.1.0.crate",
            "sha256": "a2abe9b86193656635d2411dc43050282ca48aa31c2451210f4202550afb7526",
            "destination": "crates/toml_parser-1.1.2+spec-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml_write/toml_write-0.1.2.crate",
            "sha256": "5d99f8c9a7727884afe522e9bd5edbfc91a3312b36a77b5fb8926e4c31a41801",
            "destination": "crates/toml_write-0.1.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/toml_writer/toml_writer-1.1.1+spec-1.1.0.crate",
            "sha256": "756daf9b1013ebe47a8776667b466417e2d4c5679d441c26230efd9ef78692db",
            "destination": "crates/toml_writer-1.1.1+spec-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/tracing/tracing-0.1.44.crate",
            "sha256": "63e71662fa4b2a2c3a26f570f037eb95bb1f85397f3cd8076caed2f026a6d100",
            "destination": "crates/tracing-0.1.44",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/tracing-attributes/tracing-attributes-0.1.31.crate",
            "sha256": "7490cfa5ec963746568740651ac6781f701c9c5ea257c58e057f3ba8cf69e8da",
            "destination": "crates/tracing-attributes-0.1.31",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/tracing-core/tracing-core-0.1.36.crate",
            "sha256": "db97caf9d906fbde555dd62fa95ddba9eecfd14cb388e4f491a66d74cd5fb79a",
            "destination": "crates/tracing-core-0.1.36",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/tracing-log/tracing-log-0.2.0.crate",
            "sha256": "ee855f1f400bd0e5c02d150ae5de3840039a3f54b025156404e34c23c03f47c3",
            "destination": "crates/tracing-log-0.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/tracing-serde/tracing-serde-0.2.0.crate",
            "sha256": "704b1aeb7be0d0a84fc9828cae51dab5970fee5088f83d1dd7ee6f6246fc6ff1",
            "destination": "crates/tracing-serde-0.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/tracing-subscriber/tracing-subscriber-0.3.23.crate",
            "sha256": "cb7f578e5945fb242538965c2d0b04418d38ec25c79d160cd279bf0731c8d319",
            "destination": "crates/tracing-subscriber-0.3.23",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/trycmd/trycmd-1.2.0.crate",
            "sha256": "218889993f76bda9b2ef57c12c3cab0eef4fd54ec7b36d1704849867f69e7bb4",
            "destination": "crates/trycmd-1.2.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/twox-hash/twox-hash-2.1.2.crate",
            "sha256": "9ea3136b675547379c4bd395ca6b938e5ad3c3d20fad76e7fe85f9e0d011419c",
            "destination": "crates/twox-hash-2.1.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/typed-path/typed-path-0.12.3.crate",
            "sha256": "8e28f89b80c87b8fb0cf04ab448d5dd0dd0ade2f8891bae878de66a75a28600e",
            "destination": "crates/typed-path-0.12.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/typenum/typenum-1.20.0.crate",
            "sha256": "40ce102ab67701b8526c123c1bab5cbe42d7040ccfd0f64af1a385808d2f43de",
            "destination": "crates/typenum-1.20.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/unicase/unicase-2.9.0.crate",
            "sha256": "dbc4bc3a9f746d862c45cb89d705aa10f187bb96c76001afab07a0d35ce60142",
            "destination": "crates/unicase-2.9.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/unicode-ident/unicode-ident-1.0.24.crate",
            "sha256": "e6e4313cd5fcd3dad5cafa179702e2b244f760991f45397d14d4ebf38247da75",
            "destination": "crates/unicode-ident-1.0.24",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/unicode-linebreak/unicode-linebreak-0.1.5.crate",
            "sha256": "3b09c83c3c29d37506a3e260c08c03743a6bb66a9cd432c6934ab501a190571f",
            "destination": "crates/unicode-linebreak-0.1.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/unicode-segmentation/unicode-segmentation-1.13.2.crate",
            "sha256": "9629274872b2bfaf8d66f5f15725007f635594914870f65218920345aa11aa8c",
            "destination": "crates/unicode-segmentation-1.13.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/unicode-width/unicode-width-0.2.2.crate",
            "sha256": "b4ac048d71ede7ee76d585517add45da530660ef4390e49b098733c6e897f254",
            "destination": "crates/unicode-width-0.2.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/unicode-xid/unicode-xid-0.2.6.crate",
            "sha256": "ebc1c04c71510c7f702b52b7c350734c9ff1295c464a03335b00bb84fc54f853",
            "destination": "crates/unicode-xid-0.2.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/unit-prefix/unit-prefix-0.5.2.crate",
            "sha256": "81e544489bf3d8ef66c953931f56617f423cd4b5494be343d9b9d3dda037b9a3",
            "destination": "crates/unit-prefix-0.5.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/unscanny/unscanny-0.1.0.crate",
            "sha256": "e9df2af067a7953e9c3831320f35c1cc0600c30d44d9f7a12b01db1cd88d6b47",
            "destination": "crates/unscanny-0.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/untrusted/untrusted-0.9.0.crate",
            "sha256": "8ecb6da28b8a351d773b68d5825ac39017e680750f980f3a1a85cd8dd28a47c1",
            "destination": "crates/untrusted-0.9.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/ureq/ureq-3.3.0.crate",
            "sha256": "dea7109cdcd5864d4eeb1b58a1648dc9bf520360d7af16ec26d0a9354bafcfc0",
            "destination": "crates/ureq-3.3.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/ureq-proto/ureq-proto-0.6.0.crate",
            "sha256": "e994ba84b0bd1b1b0cf92878b7ef898a5c1760108fe7b6010327e274917a808c",
            "destination": "crates/ureq-proto-0.6.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/url/url-2.5.8.crate",
            "sha256": "ff67a8a4397373c3ef660812acab3268222035010ab8680ec4215f38ba3d0eed",
            "destination": "crates/url-2.5.8",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/urlencoding/urlencoding-2.1.3.crate",
            "sha256": "daf8dba3b7eb870caf1ddeed7bc9d2a049f3cfdfae7cb521b087cc33ae4c49da",
            "destination": "crates/urlencoding-2.1.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/utf8-zero/utf8-zero-0.8.1.crate",
            "sha256": "b8c0a043c9540bae7c578c88f91dda8bd82e59ae27c21baca69c8b191aaf5a6e",
            "destination": "crates/utf8-zero-0.8.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/utf8_iter/utf8_iter-1.0.4.crate",
            "sha256": "b6c140620e7ffbb22c2dee59cafe6084a59b5ffc27a8859a5f0d494b5d52b6be",
            "destination": "crates/utf8_iter-1.0.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/utf8parse/utf8parse-0.2.2.crate",
            "sha256": "06abde3611657adf66d383f00b093d7faecc7fa57071cce2578660c9f1010821",
            "destination": "crates/utf8parse-0.2.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/uuid/uuid-1.23.1.crate",
            "sha256": "ddd74a9687298c6858e9b88ec8935ec45d22e8fd5e6394fa1bd4e99a87789c76",
            "destination": "crates/uuid-1.23.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/validator/validator-0.19.0.crate",
            "sha256": "d0b4a29d8709210980a09379f27ee31549b73292c87ab9899beee1c0d3be6303",
            "destination": "crates/validator-0.19.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/valuable/valuable-0.1.1.crate",
            "sha256": "ba73ea9cf16a25df0c8caa16c51acb937d5712a8429db78a3ee29d5dcacd3a65",
            "destination": "crates/valuable-0.1.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/vcpkg/vcpkg-0.2.15.crate",
            "sha256": "accd4ea62f7bb7a82fe23066fb0957d48ef677f6eeb8215f372f52e48bb32426",
            "destination": "crates/vcpkg-0.2.15",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/version-ranges/version-ranges-0.1.3.crate",
            "sha256": "31e9bd4e9c9ff6a2a9b5969462ba26216af3e010df0377dad8320ab515262ef8",
            "destination": "crates/version-ranges-0.1.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/version_check/version_check-0.9.5.crate",
            "sha256": "0b928f33d975fc6ad9f86c8f283853ad26bdd5b10b7f1542aa2fa15e2289105a",
            "destination": "crates/version_check-0.9.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/versions/versions-7.0.0.crate",
            "sha256": "80a7e511ce1795821207a837b7b1c8d8aca0c648810966ad200446ae58f6667f",
            "destination": "crates/versions-7.0.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wait-timeout/wait-timeout-0.2.1.crate",
            "sha256": "09ac3b126d3914f9849036f826e054cbabdc8519970b8998ddaf3b5bd3c65f11",
            "destination": "crates/wait-timeout-0.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/walkdir/walkdir-2.5.0.crate",
            "sha256": "29790946404f91d9c5d06f9874efddea1dc06c5efe94541a7d6863108e3a5e4b",
            "destination": "crates/walkdir-2.5.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasi/wasi-0.11.1+wasi-snapshot-preview1.crate",
            "sha256": "ccf3ec651a847eb01de73ccad15eb7d99f80485de043efb2f370cd654f4ea44b",
            "destination": "crates/wasi-0.11.1+wasi-snapshot-preview1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasip2/wasip2-1.0.3+wasi-0.2.9.crate",
            "sha256": "20064672db26d7cdc89c7798c48a0fdfac8213434a1186e5ef29fd560ae223d6",
            "destination": "crates/wasip2-1.0.3+wasi-0.2.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasip3/wasip3-0.4.0+wasi-0.3.0-rc-2026-01-06.crate",
            "sha256": "5428f8bf88ea5ddc08faddef2ac4a67e390b88186c703ce6dbd955e1c145aca5",
            "destination": "crates/wasip3-0.4.0+wasi-0.3.0-rc-2026-01-06",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasm-bindgen/wasm-bindgen-0.2.118.crate",
            "sha256": "0bf938a0bacb0469e83c1e148908bd7d5a6010354cf4fb73279b7447422e3a89",
            "destination": "crates/wasm-bindgen-0.2.118",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasm-bindgen-macro/wasm-bindgen-macro-0.2.118.crate",
            "sha256": "eeff24f84126c0ec2db7a449f0c2ec963c6a49efe0698c4242929da037ca28ed",
            "destination": "crates/wasm-bindgen-macro-0.2.118",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasm-bindgen-macro-support/wasm-bindgen-macro-support-0.2.118.crate",
            "sha256": "9d08065faf983b2b80a79fd87d8254c409281cf7de75fc4b773019824196c904",
            "destination": "crates/wasm-bindgen-macro-support-0.2.118",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasm-bindgen-shared/wasm-bindgen-shared-0.2.118.crate",
            "sha256": "5fd04d9e306f1907bd13c6361b5c6bfc7b3b3c095ed3f8a9246390f8dbdee129",
            "destination": "crates/wasm-bindgen-shared-0.2.118",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasm-encoder/wasm-encoder-0.244.0.crate",
            "sha256": "990065f2fe63003fe337b932cfb5e3b80e0b4d0f5ff650e6985b1048f62c8319",
            "destination": "crates/wasm-encoder-0.244.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasm-metadata/wasm-metadata-0.244.0.crate",
            "sha256": "bb0e353e6a2fbdc176932bbaab493762eb1255a7900fe0fea1a2f96c296cc909",
            "destination": "crates/wasm-metadata-0.244.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wasmparser/wasmparser-0.244.0.crate",
            "sha256": "47b807c72e1bac69382b3a6fb3dbe8ea4c0ed87ff5629b8685ae6b9a611028fe",
            "destination": "crates/wasmparser-0.244.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/web-time/web-time-1.1.0.crate",
            "sha256": "5a6580f308b1fad9207618087a65c04e7a10bc77e02c8e84e9b00dd4b12fa0bb",
            "destination": "crates/web-time-1.1.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/webpki-root-certs/webpki-root-certs-1.0.7.crate",
            "sha256": "f31141ce3fc3e300ae89b78c0dd67f9708061d1d2eda54b8209346fd6be9a92c",
            "destination": "crates/webpki-root-certs-1.0.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/webpki-roots/webpki-roots-1.0.7.crate",
            "sha256": "52f5ee44c96cf55f1b349600768e3ece3a8f26010c05265ab73f945bb1a2eb9d",
            "destination": "crates/webpki-roots-1.0.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/which/which-8.0.2.crate",
            "sha256": "81995fafaaaf6ae47a7d0cc83c67caf92aeb7e5331650ae6ff856f7c0c60c459",
            "destination": "crates/which-8.0.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wild/wild-2.2.1.crate",
            "sha256": "a3131afc8c575281e1e80f36ed6a092aa502c08b18ed7524e86fbbb12bb410e1",
            "destination": "crates/wild-2.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/winapi/winapi-0.3.9.crate",
            "sha256": "5c839a674fcd7a98952e593242ea400abe93992746761e38641405d28b00f419",
            "destination": "crates/winapi-0.3.9",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/winapi-i686-pc-windows-gnu/winapi-i686-pc-windows-gnu-0.4.0.crate",
            "sha256": "ac3b87c63620426dd9b991e5ce0329eff545bccbbb34f3be09ff6fb6ab51b7b6",
            "destination": "crates/winapi-i686-pc-windows-gnu-0.4.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/winapi-util/winapi-util-0.1.11.crate",
            "sha256": "c2a7b1c03c876122aa43f3020e6c3c3ee5c05081c9a00739faf7503aeba10d22",
            "destination": "crates/winapi-util-0.1.11",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/winapi-x86_64-pc-windows-gnu/winapi-x86_64-pc-windows-gnu-0.4.0.crate",
            "sha256": "712e227841d057c1ee1cd2fb22fa7e5a5461ae8e48fa2ca79ec42cfc1931183f",
            "destination": "crates/winapi-x86_64-pc-windows-gnu-0.4.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows/windows-0.62.2.crate",
            "sha256": "527fadee13e0c05939a6a05d5bd6eec6cd2e3dbd648b9f8e447c6518133d8580",
            "destination": "crates/windows-0.62.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-collections/windows-collections-0.3.2.crate",
            "sha256": "23b2d95af1a8a14a3c7367e1ed4fc9c20e0a26e79551b1454d72583c97cc6610",
            "destination": "crates/windows-collections-0.3.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-core/windows-core-0.62.2.crate",
            "sha256": "b8e83a14d34d0623b51dce9581199302a221863196a1dde71a7663a4c2be9deb",
            "destination": "crates/windows-core-0.62.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-future/windows-future-0.3.2.crate",
            "sha256": "e1d6f90251fe18a279739e78025bd6ddc52a7e22f921070ccdc67dde84c605cb",
            "destination": "crates/windows-future-0.3.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-implement/windows-implement-0.60.2.crate",
            "sha256": "053e2e040ab57b9dc951b72c264860db7eb3b0200ba345b4e4c3b14f67855ddf",
            "destination": "crates/windows-implement-0.60.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-interface/windows-interface-0.59.3.crate",
            "sha256": "3f316c4a2570ba26bbec722032c4099d8c8bc095efccdc15688708623367e358",
            "destination": "crates/windows-interface-0.59.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-link/windows-link-0.2.1.crate",
            "sha256": "f0805222e57f7521d6a62e36fa9163bc891acd422f971defe97d64e70d0a4fe5",
            "destination": "crates/windows-link-0.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-numerics/windows-numerics-0.3.1.crate",
            "sha256": "6e2e40844ac143cdb44aead537bbf727de9b044e107a0f1220392177d15b0f26",
            "destination": "crates/windows-numerics-0.3.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-result/windows-result-0.4.1.crate",
            "sha256": "7781fa89eaf60850ac3d2da7af8e5242a5ea78d1a11c49bf2910bb5a73853eb5",
            "destination": "crates/windows-result-0.4.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-strings/windows-strings-0.5.1.crate",
            "sha256": "7837d08f69c77cf6b07689544538e017c1bfcf57e34b4c0ff58e6c2cd3b37091",
            "destination": "crates/windows-strings-0.5.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-sys/windows-sys-0.45.0.crate",
            "sha256": "75283be5efb2831d37ea142365f009c02ec203cd29a3ebecbc093d52315b66d0",
            "destination": "crates/windows-sys-0.45.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-sys/windows-sys-0.52.0.crate",
            "sha256": "282be5f36a8ce781fad8c8ae18fa3f9beff57ec1b52cb3de0789201425d9a33d",
            "destination": "crates/windows-sys-0.52.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-sys/windows-sys-0.59.0.crate",
            "sha256": "1e38bc4d79ed67fd075bcc251a1c39b32a1776bbe92e5bef1f0bf1f8c531853b",
            "destination": "crates/windows-sys-0.59.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-sys/windows-sys-0.60.2.crate",
            "sha256": "f2f500e4d28234f72040990ec9d39e3a6b950f9f22d3dba18416c35882612bcb",
            "destination": "crates/windows-sys-0.60.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-sys/windows-sys-0.61.2.crate",
            "sha256": "ae137229bcbd6cdf0f7b80a31df61766145077ddf49416a728b02cb3921ff3fc",
            "destination": "crates/windows-sys-0.61.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-targets/windows-targets-0.42.2.crate",
            "sha256": "8e5180c00cd44c9b1c88adb3693291f1cd93605ded80c250a75d472756b4d071",
            "destination": "crates/windows-targets-0.42.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-targets/windows-targets-0.52.6.crate",
            "sha256": "9b724f72796e036ab90c1021d4780d4d3d648aca59e491e6b98e725b84e99973",
            "destination": "crates/windows-targets-0.52.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-targets/windows-targets-0.53.5.crate",
            "sha256": "4945f9f551b88e0d65f3db0bc25c33b8acea4d9e41163edf90dcd0b19f9069f3",
            "destination": "crates/windows-targets-0.53.5",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows-threading/windows-threading-0.2.1.crate",
            "sha256": "3949bd5b99cafdf1c7ca86b43ca564028dfe27d66958f2470940f73d86d75b37",
            "destination": "crates/windows-threading-0.2.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_aarch64_gnullvm/windows_aarch64_gnullvm-0.42.2.crate",
            "sha256": "597a5118570b68bc08d8d59125332c54f1ba9d9adeedeef5b99b02ba2b0698f8",
            "destination": "crates/windows_aarch64_gnullvm-0.42.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_aarch64_gnullvm/windows_aarch64_gnullvm-0.52.6.crate",
            "sha256": "32a4622180e7a0ec044bb555404c800bc9fd9ec262ec147edd5989ccd0c02cd3",
            "destination": "crates/windows_aarch64_gnullvm-0.52.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_aarch64_gnullvm/windows_aarch64_gnullvm-0.53.1.crate",
            "sha256": "a9d8416fa8b42f5c947f8482c43e7d89e73a173cead56d044f6a56104a6d1b53",
            "destination": "crates/windows_aarch64_gnullvm-0.53.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_aarch64_msvc/windows_aarch64_msvc-0.42.2.crate",
            "sha256": "e08e8864a60f06ef0d0ff4ba04124db8b0fb3be5776a5cd47641e942e58c4d43",
            "destination": "crates/windows_aarch64_msvc-0.42.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_aarch64_msvc/windows_aarch64_msvc-0.52.6.crate",
            "sha256": "09ec2a7bb152e2252b53fa7803150007879548bc709c039df7627cabbd05d469",
            "destination": "crates/windows_aarch64_msvc-0.52.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_aarch64_msvc/windows_aarch64_msvc-0.53.1.crate",
            "sha256": "b9d782e804c2f632e395708e99a94275910eb9100b2114651e04744e9b125006",
            "destination": "crates/windows_aarch64_msvc-0.53.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_i686_gnu/windows_i686_gnu-0.42.2.crate",
            "sha256": "c61d927d8da41da96a81f029489353e68739737d3beca43145c8afec9a31a84f",
            "destination": "crates/windows_i686_gnu-0.42.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_i686_gnu/windows_i686_gnu-0.52.6.crate",
            "sha256": "8e9b5ad5ab802e97eb8e295ac6720e509ee4c243f69d781394014ebfe8bbfa0b",
            "destination": "crates/windows_i686_gnu-0.52.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_i686_gnu/windows_i686_gnu-0.53.1.crate",
            "sha256": "960e6da069d81e09becb0ca57a65220ddff016ff2d6af6a223cf372a506593a3",
            "destination": "crates/windows_i686_gnu-0.53.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_i686_gnullvm/windows_i686_gnullvm-0.52.6.crate",
            "sha256": "0eee52d38c090b3caa76c563b86c3a4bd71ef1a819287c19d586d7334ae8ed66",
            "destination": "crates/windows_i686_gnullvm-0.52.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_i686_gnullvm/windows_i686_gnullvm-0.53.1.crate",
            "sha256": "fa7359d10048f68ab8b09fa71c3daccfb0e9b559aed648a8f95469c27057180c",
            "destination": "crates/windows_i686_gnullvm-0.53.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_i686_msvc/windows_i686_msvc-0.42.2.crate",
            "sha256": "44d840b6ec649f480a41c8d80f9c65108b92d89345dd94027bfe06ac444d1060",
            "destination": "crates/windows_i686_msvc-0.42.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_i686_msvc/windows_i686_msvc-0.52.6.crate",
            "sha256": "240948bc05c5e7c6dabba28bf89d89ffce3e303022809e73deaefe4f6ec56c66",
            "destination": "crates/windows_i686_msvc-0.52.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_i686_msvc/windows_i686_msvc-0.53.1.crate",
            "sha256": "1e7ac75179f18232fe9c285163565a57ef8d3c89254a30685b57d83a38d326c2",
            "destination": "crates/windows_i686_msvc-0.53.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_x86_64_gnu/windows_x86_64_gnu-0.42.2.crate",
            "sha256": "8de912b8b8feb55c064867cf047dda097f92d51efad5b491dfb98f6bbb70cb36",
            "destination": "crates/windows_x86_64_gnu-0.42.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_x86_64_gnu/windows_x86_64_gnu-0.52.6.crate",
            "sha256": "147a5c80aabfbf0c7d901cb5895d1de30ef2907eb21fbbab29ca94c5b08b1a78",
            "destination": "crates/windows_x86_64_gnu-0.52.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_x86_64_gnu/windows_x86_64_gnu-0.53.1.crate",
            "sha256": "9c3842cdd74a865a8066ab39c8a7a473c0778a3f29370b5fd6b4b9aa7df4a499",
            "destination": "crates/windows_x86_64_gnu-0.53.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_x86_64_gnullvm/windows_x86_64_gnullvm-0.42.2.crate",
            "sha256": "26d41b46a36d453748aedef1486d5c7a85db22e56aff34643984ea85514e94a3",
            "destination": "crates/windows_x86_64_gnullvm-0.42.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_x86_64_gnullvm/windows_x86_64_gnullvm-0.52.6.crate",
            "sha256": "24d5b23dc417412679681396f2b49f3de8c1473deb516bd34410872eff51ed0d",
            "destination": "crates/windows_x86_64_gnullvm-0.52.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_x86_64_gnullvm/windows_x86_64_gnullvm-0.53.1.crate",
            "sha256": "0ffa179e2d07eee8ad8f57493436566c7cc30ac536a3379fdf008f47f6bb7ae1",
            "destination": "crates/windows_x86_64_gnullvm-0.53.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_x86_64_msvc/windows_x86_64_msvc-0.42.2.crate",
            "sha256": "9aec5da331524158c6d1a4ac0ab1541149c0b9505fde06423b02f5ef0106b9f0",
            "destination": "crates/windows_x86_64_msvc-0.42.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_x86_64_msvc/windows_x86_64_msvc-0.52.6.crate",
            "sha256": "589f6da84c646204747d1270a2a5661ea66ed1cced2631d546fdfb155959f9ec",
            "destination": "crates/windows_x86_64_msvc-0.52.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/windows_x86_64_msvc/windows_x86_64_msvc-0.53.1.crate",
            "sha256": "d6bbff5f0aada427a1e5a6da5f1f98158182f26556f345ac9e04d36d0ebed650",
            "destination": "crates/windows_x86_64_msvc-0.53.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/winnow/winnow-0.7.15.crate",
            "sha256": "df79d97927682d2fd8adb29682d1140b343be4ac0f08fd68b7765d9c059d3945",
            "destination": "crates/winnow-0.7.15",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/winnow/winnow-1.0.1.crate",
            "sha256": "09dac053f1cd375980747450bfc7250c264eaae0583872e845c0c7cd578872b5",
            "destination": "crates/winnow-1.0.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wit-bindgen/wit-bindgen-0.51.0.crate",
            "sha256": "d7249219f66ced02969388cf2bb044a09756a083d0fab1e566056b04d9fbcaa5",
            "destination": "crates/wit-bindgen-0.51.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wit-bindgen/wit-bindgen-0.57.1.crate",
            "sha256": "1ebf944e87a7c253233ad6766e082e3cd714b5d03812acc24c318f549614536e",
            "destination": "crates/wit-bindgen-0.57.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wit-bindgen-core/wit-bindgen-core-0.51.0.crate",
            "sha256": "ea61de684c3ea68cb082b7a88508a8b27fcc8b797d738bfc99a82facf1d752dc",
            "destination": "crates/wit-bindgen-core-0.51.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wit-bindgen-rust/wit-bindgen-rust-0.51.0.crate",
            "sha256": "b7c566e0f4b284dd6561c786d9cb0142da491f46a9fbed79ea69cdad5db17f21",
            "destination": "crates/wit-bindgen-rust-0.51.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wit-bindgen-rust-macro/wit-bindgen-rust-macro-0.51.0.crate",
            "sha256": "0c0f9bfd77e6a48eccf51359e3ae77140a7f50b1e2ebfe62422d8afdaffab17a",
            "destination": "crates/wit-bindgen-rust-macro-0.51.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wit-component/wit-component-0.244.0.crate",
            "sha256": "9d66ea20e9553b30172b5e831994e35fbde2d165325bec84fc43dbf6f4eb9cb2",
            "destination": "crates/wit-component-0.244.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/wit-parser/wit-parser-0.244.0.crate",
            "sha256": "ecc8ac4bc1dc3381b7f59c34f00b67e18f910c2c0f50015669dde7def656a736",
            "destination": "crates/wit-parser-0.244.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/writeable/writeable-0.6.3.crate",
            "sha256": "1ffae5123b2d3fc086436f8834ae3ab053a283cfac8fe0a0b8eaae044768a4c4",
            "destination": "crates/writeable-0.6.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/xattr/xattr-1.6.1.crate",
            "sha256": "32e45ad4206f6d2479085147f02bc2ef834ac85886624a23575ae137c8aa8156",
            "destination": "crates/xattr-1.6.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/xml-rs/xml-rs-0.8.28.crate",
            "sha256": "3ae8337f8a065cfc972643663ea4279e04e7256de865aa66fe25cec5fb912d3f",
            "destination": "crates/xml-rs-0.8.28",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/xwin/xwin-0.10.0.crate",
            "sha256": "e3ae2ef8d627ac8d97b3aeb67e4b711520154edca5cc80fbec551415c7b671ef",
            "destination": "crates/xwin-0.10.0",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/xz2/xz2-0.1.7.crate",
            "sha256": "388c44dc09d76f1536602ead6d325eb532f5c122f17782bd57fb47baeeb767e2",
            "destination": "crates/xz2-0.1.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/yansi/yansi-1.0.1.crate",
            "sha256": "cfe53a6657fd280eaa890a3bc59152892ffa3e30101319d168b781ed6529b049",
            "destination": "crates/yansi-1.0.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/yoke/yoke-0.8.2.crate",
            "sha256": "abe8c5fda708d9ca3df187cae8bfb9ceda00dd96231bed36e445a1a48e66f9ca",
            "destination": "crates/yoke-0.8.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/yoke-derive/yoke-derive-0.8.2.crate",
            "sha256": "de844c262c8848816172cef550288e7dc6c7b7814b4ee56b3e1553f275f1858e",
            "destination": "crates/yoke-derive-0.8.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zerofrom/zerofrom-0.1.7.crate",
            "sha256": "69faa1f2a1ea75661980b013019ed6687ed0e83d069bc1114e2cc74c6c04c4df",
            "destination": "crates/zerofrom-0.1.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zerofrom-derive/zerofrom-derive-0.1.7.crate",
            "sha256": "11532158c46691caf0f2593ea8358fed6bbf68a0315e80aae9bd41fbade684a1",
            "destination": "crates/zerofrom-derive-0.1.7",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zeroize/zeroize-1.8.2.crate",
            "sha256": "b97154e67e32c85465826e8bcc1c59429aaaf107c1e4a9e53c8d8ccd5eff88d0",
            "destination": "crates/zeroize-1.8.2",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zerotrie/zerotrie-0.2.4.crate",
            "sha256": "0f9152d31db0792fa83f70fb2f83148effb5c1f5b8c7686c3459e361d9bc20bf",
            "destination": "crates/zerotrie-0.2.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zerovec/zerovec-0.11.6.crate",
            "sha256": "90f911cbc359ab6af17377d242225f4d75119aec87ea711a880987b18cd7b239",
            "destination": "crates/zerovec-0.11.6",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zerovec-derive/zerovec-derive-0.11.3.crate",
            "sha256": "625dc425cab0dca6dc3c3319506e6593dcb08a9f387ea3b284dbd52a92c40555",
            "destination": "crates/zerovec-derive-0.11.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zip/zip-8.5.1.crate",
            "sha256": "dcab981e19633ebcf0b001ddd37dd802996098bc1864f90b7c5d970ce76c1d59",
            "destination": "crates/zip-8.5.1",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zlib-rs/zlib-rs-0.6.3.crate",
            "sha256": "3be3d40e40a133f9c916ee3f9f4fa2d9d63435b5fbe1bfc6d9dae0aa0ada1513",
            "destination": "crates/zlib-rs-0.6.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zmij/zmij-1.0.21.crate",
            "sha256": "b8848ee67ecc8aedbaf3e4122217aff892639231befc6a1b58d29fff4c2cabaa",
            "destination": "crates/zmij-1.0.21",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zopfli/zopfli-0.8.3.crate",
            "sha256": "f05cd8797d63865425ff89b5c4a48804f35ba0ce8d125800027ad6017d2b5249",
            "destination": "crates/zopfli-0.8.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zstd/zstd-0.13.3.crate",
            "sha256": "e91ee311a569c327171651566e07972200e76fcfe2242a4fa446149a3881c08a",
            "destination": "crates/zstd-0.13.3",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zstd-safe/zstd-safe-7.2.4.crate",
            "sha256": "8f49c4d5f0abb602a93fb8736af2a4f4dd9512e36f7f570d66e65ff867ed3b9d",
            "destination": "crates/zstd-safe-7.2.4",
            "archive": True,
          },
          {
            "url": "https://static.crates.io/crates/zstd-sys/zstd-sys-2.0.16+zstd.1.5.7.crate",
            "sha256": "91e19ebc2adc8f83e43039e79776e3fda8ca919132d68a1fed6a5faca2683748",
            "destination": "crates/zstd-sys-2.0.16+zstd.1.5.7",
            "archive": True,
          },
          {
            "url": "https://raw.githubusercontent.com/nichmor/arwen/e6ce6f09adb0d39381b7575d2eb2b32517a12557/LICENSE",
            "sha256": "84854a8d791e42edaa2f6a907ea41aca82cc6166d2764ee119a247944c2e2785",
            "destination": "supplementary/8a6598d74f990a797c67c334-1/LICENSE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/akhilles/crc-catalog/b500ea693c552f8d946e290722a7b3ee8b9a7ee2/LICENSES/Apache-2.0.txt",
            "sha256": "d3cdb764b98283ee7c3a3cea8d374e2a2957322374378d1f3263f4d512741fc3",
            "destination": "supplementary/742bd84fbcfdde00d20d6952-1/Apache-2.0.txt",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/akhilles/crc-catalog/b500ea693c552f8d946e290722a7b3ee8b9a7ee2/LICENSES/MIT.txt",
            "sha256": "5ef8fcfb6cccec8fcae043c834099a60c8b7406408db576e026d2b7e67dc5cf5",
            "destination": "supplementary/742bd84fbcfdde00d20d6952-2/MIT.txt",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/CycloneDX/cyclonedx-rust-cargo/649dcba64d9e0e34e233450e0f1e7b96ea95d02d/LICENSE",
            "sha256": "8d774b8e55770e19ccdbebe68a10c7505efaa6988257e87bfc58bf0c6675817b",
            "destination": "supplementary/435fa1ba3bb0312a3aa3bf48-1/LICENSE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/CycloneDX/cyclonedx-rust-cargo/649dcba64d9e0e34e233450e0f1e7b96ea95d02d/NOTICE",
            "sha256": "b4f86283f298a2b75372e8d2406c8406de1f70e91f0f78a784919ae581ea8de5",
            "destination": "supplementary/435fa1ba3bb0312a3aa3bf48-2/NOTICE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/jni-rs/jni-sys/64d77b7a5f119d7b55b4e2c169a4668067ff59e6/LICENSE-MIT",
            "sha256": "1d85bd754b04ceec93e98e890edd1fa3c6a22e81bcb32135806beeccefa51cd1",
            "destination": "supplementary/6617a363198bc1e94bd41213-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/jni-rs/jni-sys/64d77b7a5f119d7b55b4e2c169a4668067ff59e6/LICENSE-APACHE",
            "sha256": "c6596eb7be8581c18be736c846fb9173b69eccf6ef94c5135893ec56bd92ba08",
            "destination": "supplementary/6617a363198bc1e94bd41213-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/phylum-dev/purl/93152aae4005766d3ea7dcd0e5d8beaee3f0fad8/LICENSE",
            "sha256": "93dd22d1a0fbb1ccb4e320a7ac1f5f58c7338eb11f8893756b7819cd1b62b5e3",
            "destination": "supplementary/76233634cb62216225e27f97-1/LICENSE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/udoprog/relative-path/6d267fbd85b257e4416c9f020131c6da168e1d3d/LICENSE-MIT",
            "sha256": "6485b8ed310d3f0340bf1ad1f47645069ce4069dcc6bb46c7d5c6faf41de1fdb",
            "destination": "supplementary/1b33638273fa6a2228d48f57-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/udoprog/relative-path/6d267fbd85b257e4416c9f020131c6da168e1d3d/LICENSE-APACHE",
            "sha256": "a60eea817514531668d7e00765731449fe14d059d3249e0bc93b36de45f759f2",
            "destination": "supplementary/1b33638273fa6a2228d48f57-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/rustls/rustls-platform-verifier/da3d9c36f48fb9f8f97e94f132fdab67ab0fc75b/LICENSE-MIT",
            "sha256": "1c7cf76689c837a68ed8d704994e52a0f2940c087958f860d17f3186afbdcc0c",
            "destination": "supplementary/27928674212fe70cbf269f38-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/rustls/rustls-platform-verifier/da3d9c36f48fb9f8f97e94f132fdab67ab0fc75b/LICENSE-APACHE",
            "sha256": "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4",
            "destination": "supplementary/27928674212fe70cbf269f38-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/KillingSpark/zstd-rs/fcc40ba1bc766ba38eca852cb64550c827d7068d/LICENSE",
            "sha256": "d715eb0d9cfe1cc0cc22577e387436aa568b31ca272a7c837004dc0cdde925b5",
            "destination": "supplementary/e36fdcf0c412734826af8c33-1/LICENSE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/Keats/validator/2f243314bb0e484a66c49fd2145a8e15f8449187/LICENSE",
            "sha256": "3f91b318232b91ccedaadc2b3fba4c3f3d2cc5300a685a97f24b167d11df2fe1",
            "destination": "supplementary/731c02a25d3fa8519a469d55-1/LICENSE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/tokio-rs/valuable/9efc29b6e58cef28f6566a47aa7e142a55fead77/LICENSE",
            "sha256": "ed60d479b8fd1f64e9cbc3de449a16a53ac1b3d1b6aeb9bf9d190a8e93061b44",
            "destination": "supplementary/9943e51f3f91da5551ca551f-1/LICENSE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasi-rs/06ce201370fcde0d1b0d47cac8ecb1b0b312c9f9/LICENSE-MIT",
            "sha256": "23f18e03dc49df91622fe2a76176497404e46ced8a715d9d2b67a7446571cca3",
            "destination": "supplementary/63adc2bb395e12b9b8c2b7a7-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasi-rs/06ce201370fcde0d1b0d47cac8ecb1b0b312c9f9/LICENSE-APACHE",
            "sha256": "a60eea817514531668d7e00765731449fe14d059d3249e0bc93b36de45f759f2",
            "destination": "supplementary/63adc2bb395e12b9b8c2b7a7-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasi-rs/06ce201370fcde0d1b0d47cac8ecb1b0b312c9f9/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "sha256": "268872b9816f90fd8e85db5a28d33f8150ebb8dd016653fb39ef1f94f2686bc5",
            "destination": "supplementary/63adc2bb395e12b9b8c2b7a7-3/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-MIT",
            "sha256": "23f18e03dc49df91622fe2a76176497404e46ced8a715d9d2b67a7446571cca3",
            "destination": "supplementary/82d9c127638738bcaca6b029-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-APACHE",
            "sha256": "a60eea817514531668d7e00765731449fe14d059d3249e0bc93b36de45f759f2",
            "destination": "supplementary/82d9c127638738bcaca6b029-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "sha256": "268872b9816f90fd8e85db5a28d33f8150ebb8dd016653fb39ef1f94f2686bc5",
            "destination": "supplementary/82d9c127638738bcaca6b029-3/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-MIT",
            "sha256": "23f18e03dc49df91622fe2a76176497404e46ced8a715d9d2b67a7446571cca3",
            "destination": "supplementary/aa96fb2a41287172dda2f667-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-APACHE",
            "sha256": "a60eea817514531668d7e00765731449fe14d059d3249e0bc93b36de45f759f2",
            "destination": "supplementary/aa96fb2a41287172dda2f667-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "sha256": "268872b9816f90fd8e85db5a28d33f8150ebb8dd016653fb39ef1f94f2686bc5",
            "destination": "supplementary/aa96fb2a41287172dda2f667-3/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-MIT",
            "sha256": "23f18e03dc49df91622fe2a76176497404e46ced8a715d9d2b67a7446571cca3",
            "destination": "supplementary/84899d58eae97f688f38a4c4-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-APACHE",
            "sha256": "a60eea817514531668d7e00765731449fe14d059d3249e0bc93b36de45f759f2",
            "destination": "supplementary/84899d58eae97f688f38a4c4-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "sha256": "268872b9816f90fd8e85db5a28d33f8150ebb8dd016653fb39ef1f94f2686bc5",
            "destination": "supplementary/84899d58eae97f688f38a4c4-3/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/rustls/webpki-roots/be948464fd5907af6227213a066743a161221688/LICENSE-CCADB",
            "sha256": "e271993808fec50ab29350b39539cdec611a9103f827e0aa26d61da70e2d33f8",
            "destination": "supplementary/1432b0598b7de360b02c64be-1/LICENSE-CCADB",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/rustls/webpki-roots/be948464fd5907af6227213a066743a161221688/LICENSE-CCADB",
            "sha256": "e271993808fec50ab29350b39539cdec611a9103f827e0aa26d61da70e2d33f8",
            "destination": "supplementary/8ff1a0a8dbbefc73cdba193e-1/LICENSE-CCADB",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/retep998/winapi-rs/9497609ef44cc9bcd16cd2411c0ee6ccaf5483aa/LICENSE-MIT",
            "sha256": "5b19674a1db628a475850a131956ed49521b744e3dda8f5a94141f9aba681219",
            "destination": "supplementary/56221a7d8d1cc0b2d436ae19-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/retep998/winapi-rs/9497609ef44cc9bcd16cd2411c0ee6ccaf5483aa/LICENSE-APACHE",
            "sha256": "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1",
            "destination": "supplementary/56221a7d8d1cc0b2d436ae19-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/retep998/winapi-rs/9497609ef44cc9bcd16cd2411c0ee6ccaf5483aa/LICENSE-MIT",
            "sha256": "5b19674a1db628a475850a131956ed49521b744e3dda8f5a94141f9aba681219",
            "destination": "supplementary/1f1d696cb8820030c08f0b8a-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/retep998/winapi-rs/9497609ef44cc9bcd16cd2411c0ee6ccaf5483aa/LICENSE-APACHE",
            "sha256": "b40930bbcf80744c86c46a12bc9da056641d722716c378f5659b9e555ef833e1",
            "destination": "supplementary/1f1d696cb8820030c08f0b8a-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-MIT",
            "sha256": "23f18e03dc49df91622fe2a76176497404e46ced8a715d9d2b67a7446571cca3",
            "destination": "supplementary/d5c4524e9f31c94093e56424-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-APACHE",
            "sha256": "a60eea817514531668d7e00765731449fe14d059d3249e0bc93b36de45f759f2",
            "destination": "supplementary/d5c4524e9f31c94093e56424-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "sha256": "268872b9816f90fd8e85db5a28d33f8150ebb8dd016653fb39ef1f94f2686bc5",
            "destination": "supplementary/d5c4524e9f31c94093e56424-3/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-MIT",
            "sha256": "23f18e03dc49df91622fe2a76176497404e46ced8a715d9d2b67a7446571cca3",
            "destination": "supplementary/8891c2c6ed6a608fdf697748-1/LICENSE-MIT",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-APACHE",
            "sha256": "a60eea817514531668d7e00765731449fe14d059d3249e0bc93b36de45f759f2",
            "destination": "supplementary/8891c2c6ed6a608fdf697748-2/LICENSE-APACHE",
            "archive": False,
          },
          {
            "url": "https://raw.githubusercontent.com/bytecodealliance/wasm-tools/d4e317f22c3bace76cb3205003bcc34b4929037d/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "sha256": "268872b9816f90fd8e85db5a28d33f8150ebb8dd016653fb39ef1f94f2686bc5",
            "destination": "supplementary/8891c2c6ed6a608fdf697748-3/LICENSE-Apache-2.0_WITH_LLVM-exception",
            "archive": False,
          },
          {
            "url": "https://www.apache.org/licenses/LICENSE-2.0.txt",
            "sha256": "cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30",
            "destination": "supplementary/eeb4fb3866d81e6d8ff49719-apache-2.0/LICENSE-2.0.txt",
            "archive": False,
          },
        ],
      },
      "recorded_on": "2026-10-20",
    },
    "python-packaging": {
      "version": "26.3",
      "source": {
        "url": "https://files.pythonhosted.org/packages/7d/fa/3944b40b07da9ce895c0e6303a5ab7d53da063554f534556b134a54d6093/packaging-26.3.tar.gz",
        "sha256": "94edc256424af38762eb31306eed28beb9f0efc50a8837492c9d6fd6004aed79",
        "filename": "packaging-26.3.tar.gz",
        "upload_time": "2026-08-04T18:15:28.737071Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-packaging/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/7d/fa/3944b40b07da9ce895c0e6303a5ab7d53da063554f534556b134a54d6093/packaging-26.3.tar.gz",
            "sha256": "94edc256424af38762eb31306eed28beb9f0efc50a8837492c9d6fd6004aed79",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-pathspec": {
      "version": "1.1.1",
      "source": {
        "url": "https://files.pythonhosted.org/packages/5a/82/42f767fc1c1143d6fd36efb827202a2d997a375e160a71eb2888a925aac1/pathspec-1.1.1.tar.gz",
        "sha256": "17db5ecd524104a120e173814c90367a96a98d07c45b2e10c2f3919fff91bf5a",
        "filename": "pathspec-1.1.1.tar.gz",
        "upload_time": "2026-04-27T01:46:08.907631Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-pathspec/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/5a/82/42f767fc1c1143d6fd36efb827202a2d997a375e160a71eb2888a925aac1/pathspec-1.1.1.tar.gz",
            "sha256": "17db5ecd524104a120e173814c90367a96a98d07c45b2e10c2f3919fff91bf5a",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-pluggy": {
      "version": "1.6.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/f9/e2/3e91f31a7d2b083fe6ef3fa267035b518369d9511ffab804f839851d2779/pluggy-1.6.0.tar.gz",
        "sha256": "7dcc130b76258d33b90f61b658791dede3486c3e6bfb003ee5c9bfb396dd22f3",
        "filename": "pluggy-1.6.0.tar.gz",
        "upload_time": "2025-05-15T12:30:07.975376Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-pluggy/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/f9/e2/3e91f31a7d2b083fe6ef3fa267035b518369d9511ffab804f839851d2779/pluggy-1.6.0.tar.gz",
            "sha256": "7dcc130b76258d33b90f61b658791dede3486c3e6bfb003ee5c9bfb396dd22f3",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-poetry-core": {
      "version": "2.5.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/42/b5/50f1fda26c4fe5b1d6ce5cdf0391bdfa1ca12fdcb8ad68344d5cf678fc90/poetry_core-2.5.0.tar.gz",
        "sha256": "81d04c9253b19d0604718268d781867c8f7b2128e5b25bbf1e84141eec6b89c4",
        "filename": "poetry_core-2.5.0.tar.gz",
        "upload_time": "2026-09-19T17:47:10.230654Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-poetry-core/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/42/b5/50f1fda26c4fe5b1d6ce5cdf0391bdfa1ca12fdcb8ad68344d5cf678fc90/poetry_core-2.5.0.tar.gz",
            "sha256": "81d04c9253b19d0604718268d781867c8f7b2128e5b25bbf1e84141eec6b89c4",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-pycparser": {
      "version": "3.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/1b/7d/92392ff7815c21062bea51aa7b87d45576f649f16458d78b7cf94b9ab2e6/pycparser-3.0.tar.gz",
        "sha256": "600f49d217304a5902ac3c37e1281c9fe94e4d0489de643a9504c5cdfdfc6b29",
        "filename": "pycparser-3.0.tar.gz",
        "upload_time": "2026-01-21T14:26:51.890565Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-pycparser/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/1b/7d/92392ff7815c21062bea51aa7b87d45576f649f16458d78b7cf94b9ab2e6/pycparser-3.0.tar.gz",
            "sha256": "600f49d217304a5902ac3c37e1281c9fe94e4d0489de643a9504c5cdfdfc6b29",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-pyjwt": {
      "version": "2.15.1",
      "source": {
        "url": "https://files.pythonhosted.org/packages/43/ea/5194e52748b0da83d71e082d75496eaec6e58f419f5e184786ded517e6a9/pyjwt-2.15.1.tar.gz",
        "sha256": "4f259e80cdfb6b3fc18a7de51fd1ef9ec79652f25019bae68975ca2468a34df8",
        "filename": "pyjwt-2.15.1.tar.gz",
        "upload_time": "2026-09-28T18:40:42.598678Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-pyjwt/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/43/ea/5194e52748b0da83d71e082d75496eaec6e58f419f5e184786ded517e6a9/pyjwt-2.15.1.tar.gz",
            "sha256": "4f259e80cdfb6b3fc18a7de51fd1ef9ec79652f25019bae68975ca2468a34df8",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-requests": {
      "version": "2.34.2",
      "source": {
        "url": "https://files.pythonhosted.org/packages/ac/c3/e2a2b89f2d3e2179abd6d00ebd70bff6273f37fb3e0cc209f48b39d00cbf/requests-2.34.2.tar.gz",
        "sha256": "f288924cae4e29463698d6d60bc6a4da69c89185ad1e0bcc4104f584e960b9ed",
        "filename": "requests-2.34.2.tar.gz",
        "upload_time": "2026-05-14T19:25:27.735762Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-requests/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/ac/c3/e2a2b89f2d3e2179abd6d00ebd70bff6273f37fb3e0cc209f48b39d00cbf/requests-2.34.2.tar.gz",
            "sha256": "f288924cae4e29463698d6d60bc6a4da69c89185ad1e0bcc4104f584e960b9ed",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-setuptools": {
      "version": "84.0.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/6d/44/f5da03a8ef95d369145c5bb53050e7877c9f3d312e128605fd9504829143/setuptools-84.0.0.tar.gz",
        "sha256": "f4695c21257f0d9b537ec2692c941d02ee143b7cc1276941349a546573b2ef73",
        "filename": "setuptools-84.0.0.tar.gz",
        "upload_time": "2026-08-08T18:27:58.365696Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-setuptools/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/6d/44/f5da03a8ef95d369145c5bb53050e7877c9f3d312e128605fd9504829143/setuptools-84.0.0.tar.gz",
            "sha256": "f4695c21257f0d9b537ec2692c941d02ee143b7cc1276941349a546573b2ef73",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-setuptools-scm": {
      "version": "10.3.4",
      "source": {
        "url": "https://files.pythonhosted.org/packages/85/d8/fc143f88819ccf10ba2388ba86732ee2de193e578234e25a783f6cc14bf7/setuptools_scm-10.3.4.tar.gz",
        "sha256": "a69f28bfc245608781205e912faae437c2b2165773afa4e7b979d77447a69dd2",
        "filename": "setuptools_scm-10.3.4.tar.gz",
        "upload_time": "2026-09-23T19:21:42.950372Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-setuptools-scm/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/85/d8/fc143f88819ccf10ba2388ba86732ee2de193e578234e25a783f6cc14bf7/setuptools_scm-10.3.4.tar.gz",
            "sha256": "a69f28bfc245608781205e912faae437c2b2165773afa4e7b979d77447a69dd2",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-tomlkit": {
      "version": "0.15.1",
      "source": {
        "url": "https://files.pythonhosted.org/packages/94/96/e07752635b98536177fa1f37671c8f3cdde2e724c6bcf6034b2cfb571565/tomlkit-0.15.1.tar.gz",
        "sha256": "e25bbf38843005246210a12982776f27f99cb9be67160e14434d0c0d21ee1e97",
        "filename": "tomlkit-0.15.1.tar.gz",
        "upload_time": "2026-07-17T01:48:04.562015Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-tomlkit/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/94/96/e07752635b98536177fa1f37671c8f3cdde2e724c6bcf6034b2cfb571565/tomlkit-0.15.1.tar.gz",
            "sha256": "e25bbf38843005246210a12982776f27f99cb9be67160e14434d0c0d21ee1e97",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-trove-classifiers": {
      "version": "2026.9.21.13",
      "source": {
        "url": "https://files.pythonhosted.org/packages/bf/93/af436dfaa845cab5d96f0adbc1e4f3730532d37fa249e4eb796fb1d7fc82/trove_classifiers-2026.9.21.13.tar.gz",
        "sha256": "0a9ebc8d4e2f3e8a22848c5258033035bec17a3012ac3fea16dbaa764489eb71",
        "filename": "trove_classifiers-2026.9.21.13.tar.gz",
        "upload_time": "2026-09-21T13:29:07.301512Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-trove-classifiers/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/bf/93/af436dfaa845cab5d96f0adbc1e4f3730532d37fa249e4eb796fb1d7fc82/trove_classifiers-2026.9.21.13.tar.gz",
            "sha256": "0a9ebc8d4e2f3e8a22848c5258033035bec17a3012ac3fea16dbaa764489eb71",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-typing-extensions": {
      "version": "4.16.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/f6/cc/6253133b5bb138fc3306cebfbda2c520f545d36b5be2c7255cc528bb45d6/typing_extensions-4.16.0.tar.gz",
        "sha256": "dc983d19a509c94dba722ee6abd33940f7c05a89e243c47e907eb4db6f1a43e5",
        "filename": "typing_extensions-4.16.0.tar.gz",
        "upload_time": "2026-07-02T08:40:05.920538Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-typing-extensions/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/f6/cc/6253133b5bb138fc3306cebfbda2c520f545d36b5be2c7255cc528bb45d6/typing_extensions-4.16.0.tar.gz",
            "sha256": "dc983d19a509c94dba722ee6abd33940f7c05a89e243c47e907eb4db6f1a43e5",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-urllib3": {
      "version": "2.8.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/e3/05/b17359e1cefb4f909b5e40b1b90a496d987258916dbbf88e842c729f510e/urllib3-2.8.0.tar.gz",
        "sha256": "63bf2ead4c879426ebf22ef2a781eeb4aa3b4ae798a0435506f8687fd5bb9b63",
        "filename": "urllib3-2.8.0.tar.gz",
        "upload_time": "2026-09-15T19:29:36.253420Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-urllib3/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/e3/05/b17359e1cefb4f909b5e40b1b90a496d987258916dbbf88e842c729f510e/urllib3-2.8.0.tar.gz",
            "sha256": "63bf2ead4c879426ebf22ef2a781eeb4aa3b4ae798a0435506f8687fd5bb9b63",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-vcs-versioning": {
      "version": "2.5.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/6f/a0/6977bb418312ad30f27e522c5040604d4bbf7e40ccd5a11d333afe549354/vcs_versioning-2.5.0.tar.gz",
        "sha256": "956a796e31f80fe714d219d6d1df15a6bf247d10f6d851bf4b98279d0a42da55",
        "filename": "vcs_versioning-2.5.0.tar.gz",
        "upload_time": "2026-09-23T19:21:10.795439Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-vcs-versioning/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/6f/a0/6977bb418312ad30f27e522c5040604d4bbf7e40ccd5a11d333afe549354/vcs_versioning-2.5.0.tar.gz",
            "sha256": "956a796e31f80fe714d219d6d1df15a6bf247d10f6d851bf4b98279d0a42da55",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "python-wheel": {
      "version": "0.48.0",
      "source": {
        "url": "https://files.pythonhosted.org/packages/d0/20/50ed6bdf27dec98b568a8ae25dc599f35baa3d9709f9e83fd1edb56b9a90/wheel-0.48.0.tar.gz",
        "sha256": "94800765601e9171bf5d58d066e640662842bcedcbab982b2c90787a2c987322",
        "filename": "wheel-0.48.0.tar.gz",
        "upload_time": "2026-08-11T22:02:27.327210Z",
      },
      "status": "reviewed-new-package-pin",
      "recipes": {
        "python-wheel/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/d0/20/50ed6bdf27dec98b568a8ae25dc599f35baa3d9709f9e83fd1edb56b9a90/wheel-0.48.0.tar.gz",
            "sha256": "94800765601e9171bf5d58d066e640662842bcedcbab982b2c90787a2c987322",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "readline": {
      "version": "8.3",
      "source": {
        "url": "https://ftpmirror.gnu.org/readline/readline-8.3.tar.gz",
        "sha256": "fe5383204467828cd495ee8d1d3c037a7eba1389c22bc6a041f627976f9061cc",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "readline/stages/final": [
          {
            "url": "https://ftpmirror.gnu.org/readline/readline-8.3.tar.gz",
            "sha256": "fe5383204467828cd495ee8d1d3c037a7eba1389c22bc6a041f627976f9061cc",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "rust": {
      "version": "1.99.0",
      "source": {
        "url": "https://static.rust-lang.org/dist/rustc-1.99.0-src.tar.xz",
        "sha256": "cc41916a8c84f5d9ec4f55561b44e39f43b647b133f8a6f51be9ea13c83f7036",
      },
      "upstream_revision": "b940084d7eb6a299eb4bfeb8e34901bc051e7ac4",
      "status": "reviewed-release-added-2026-10-05; monthly-pin-no-moving-resolution",
      "recipes": {
        "rust/stages/final": [
          {
            "url": "https://static.rust-lang.org/dist/rustc-1.99.0-src.tar.xz",
            "sha256": "cc41916a8c84f5d9ec4f55561b44e39f43b647b133f8a6f51be9ea13c83f7036",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://static.rust-lang.org/dist/2026-08-20/rustc-1.98.0-x86_64-unknown-linux-gnu.tar.xz",
            "sha256": "0e37cb339f447fc44d6d781073bacacebfdc5612f2600e4c7e84c266f5f3aced",
            "destination": "seed-rustc",
            "archive": True,
          },
          {
            "url": "https://static.rust-lang.org/dist/2026-08-20/rust-std-1.98.0-x86_64-unknown-linux-gnu.tar.xz",
            "sha256": "f5022e6c95a5ad23cca2513dc8281200f585fa188de6370aa37b128a43f876a3",
            "destination": "seed-rust-std",
            "archive": True,
          },
          {
            "url": "https://static.rust-lang.org/dist/2026-08-20/cargo-1.98.0-x86_64-unknown-linux-gnu.tar.xz",
            "sha256": "2f512d170d3dd23e16ababcda32ee2e6d5172d861a7af1f504e0b1e270cafab9",
            "destination": "seed-cargo",
            "archive": True,
          },
        ],
      },
    },
    "sed": {
      "version": "4.10",
      "source": {
        "url": "https://ftpmirror.gnu.org/sed/sed-4.10.tar.xz",
        "sha256": "b8e72182b2ec96a3574e2998c47b7aaa64cc20ce000d8e9ac313cc07cecf28c7",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "sed/stages/temporary": [
          {
            "url": "https://ftpmirror.gnu.org/sed/sed-4.10.tar.xz",
            "sha256": "b8e72182b2ec96a3574e2998c47b7aaa64cc20ce000d8e9ac313cc07cecf28c7",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "shadow": {
      "version": "4.20.2",
      "source": {
        "url": "https://github.com/shadow-maint/shadow/releases/download/4.20.2/shadow-4.20.2.tar.xz",
        "sha256": "b89f432b75ae55a2d852b446d0365484795fdf533ab97d550e325fa15594a224",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {},
    },
    "sqlite": {
      "version": "3.54.0",
      "source": {
        "url": "https://sqlite.org/src/tarball/sqlite.tar.gz?r=99aab2c99220a3814124a57653e6627aa91c24459bf4eb87e69c9ed0b3378a0c",
        "sha256": "7aac321c36a6e1ca2e214d14fe8f7a6b1337cbb3bcbac4c346518546e4cb910c",
      },
      "upstream_revision": "99aab2c99220a3814124a57653e6627aa91c24459bf4eb87e69c9ed0b3378a0c",
      "status": "October-1-master-candidate-recorded-October-3; acceptance-pending",
      "recipes": {
        "sqlite/stages/final": [
          {
            "url": "https://sqlite.org/src/tarball/sqlite.tar.gz?r=99aab2c99220a3814124a57653e6627aa91c24459bf4eb87e69c9ed0b3378a0c",
            "sha256": "7aac321c36a6e1ca2e214d14fe8f7a6b1337cbb3bcbac4c346518546e4cb910c",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "systemd": {
      "version": "261.2",
      "source": {
        "url": "https://github.com/systemd/systemd/archive/v261.2/systemd-261.2.tar.gz",
        "sha256": "ed1059ff964f5df35b6056434cc17cc83f86dc913f10489948a0b19b6081c5ec",
      },
      "upstream_revision": "4925d9f07fc697efccd98a93046ff535b8832445",
      "status": "reviewed-release-pin",
      "recorded_on": "2026-10-08",
      "recipes": {
        "systemd/stages/final": [
          {
            "url": "https://github.com/systemd/systemd/archive/v261.2/systemd-261.2.tar.gz",
            "sha256": "ed1059ff964f5df35b6056434cc17cc83f86dc913f10489948a0b19b6081c5ec",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "tar": {
      "version": "1.35",
      "source": {
        "url": "https://ftp.gnu.org/gnu/tar/tar-1.35.tar.xz",
        "sha256": "4d62ff37342ec7aed748535323930c7cf94acf71c3591882b26a7ea50f3edc16",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "tar/stages/temporary": [
          {
            "url": "https://ftp.gnu.org/gnu/tar/tar-1.35.tar.xz",
            "sha256": "4d62ff37342ec7aed748535323930c7cf94acf71c3591882b26a7ea50f3edc16",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "tcl": {
      "version": "8.6.18",
      "source": {
        "url": "https://downloads.sourceforge.net/tcl/tcl8.6.18-src.tar.gz",
        "sha256": "14f9af32b1767ff718477a8f974ad03c34341097e6b43f4ce54644ee974e268e",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "tcl/stages/final": [
          {
            "url": "https://downloads.sourceforge.net/tcl/tcl8.6.18-src.tar.gz",
            "sha256": "14f9af32b1767ff718477a8f974ad03c34341097e6b43f4ce54644ee974e268e",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "texinfo": {
      "version": "7.3",
      "source": {
        "url": "https://ftp.gnu.org/gnu/texinfo/texinfo-7.3.tar.xz",
        "sha256": "51f74eb0f51cfa9873b85264dfdd5d46e8957ec95b88f0fb762f63d9e164c72e",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "texinfo/stages/native-environment": [
          {
            "url": "https://ftp.gnu.org/gnu/texinfo/texinfo-7.3.tar.xz",
            "sha256": "51f74eb0f51cfa9873b85264dfdd5d46e8957ec95b88f0fb762f63d9e164c72e",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "turbovnc": {
      "version": "3.3.1",
      "source": {
        "url": "https://github.com/TurboVNC/turbovnc/releases/download/3.3.1/turbovnc-3.3.1.tar.gz",
        "sha256": "9be0a0764d89f1a234cad7775ea142a01c0efe198523456899883bd6466691da",
      },
      "upstream_revision": None,
      "status": "catalogue-only-source-pin; source-pinned-follow-on-plan",
      "license_scope": "GPL-2.0-family primary plus bundled component review pending",
      "recorded_on": "2026-10-20",
      "recipes": {
        "turbovnc/stages/final": [
          {
            "url": "https://github.com/TurboVNC/turbovnc/releases/download/3.3.1/turbovnc-3.3.1.tar.gz",
            "sha256": "9be0a0764d89f1a234cad7775ea142a01c0efe198523456899883bd6466691da",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "tzdata": {
      "version": "2026d",
      "source": {
        "url": "https://data.iana.org/time-zones/releases/tzdata2026d.tar.gz",
        "sha256": "0cb2aa8e333c3dc049badc42a0c61f21987b8cd44e107fa900bad764aacc7767",
      },
      "upstream_revision": "2026d",
      "status": "reviewed-release-pin",
      "recorded_on": "2026-10-08",
      "recipes": {
        "tzdata/stages/final": [
          {
            "url": "https://data.iana.org/time-zones/releases/tzdata2026d.tar.gz",
            "sha256": "0cb2aa8e333c3dc049badc42a0c61f21987b8cd44e107fa900bad764aacc7767",
            "destination": "upstream/tzdata-2026d",
            "archive": True,
          },
        ],
      },
    },
    "util-linux": {
      "version": "2.42.2",
      "source": {
        "url": "https://www.kernel.org/pub/linux/utils/util-linux/v2.42/util-linux-2.42.2.tar.xz",
        "sha256": "03a05d3adf9602ef128f2da05b84b3205ce60c351e5737c0370f74000679ce8a",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "util-linux/stages/native-environment": [
          {
            "url": "https://www.kernel.org/pub/linux/utils/util-linux/v2.42/util-linux-2.42.2.tar.xz",
            "sha256": "03a05d3adf9602ef128f2da05b84b3205ce60c351e5737c0370f74000679ce8a",
            "destination": "upstream",
            "archive": True,
          },
        ],
        "util-linux/stages/nologin": [
          {
            "url": "https://www.kernel.org/pub/linux/utils/util-linux/v2.42/util-linux-2.42.2.tar.xz",
            "sha256": "03a05d3adf9602ef128f2da05b84b3205ce60c351e5737c0370f74000679ce8a",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "virtualgl": {
      "version": "3.1.5",
      "source": {
        "url": "https://github.com/VirtualGL/virtualgl/releases/download/3.1.5/VirtualGL-3.1.5.tar.gz",
        "sha256": "8a3249c4fa8eea928362ca97b8fe16e5b356e3a18cd16d87e3efa72a870750b6",
      },
      "upstream_revision": None,
      "status": "catalogue-only-source-pin; source-pinned-follow-on-plan",
      "license_scope": "wxWindows Library Licence and bundled component scopes; complete review pending",
      "recorded_on": "2026-10-20",
      "recipes": {},
    },
    "xcb-proto": {
      "version": "1.17.0",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/proto/xcb-proto-1.17.0.tar.xz",
        "sha256": "2c1bacd2110f4799f74de6ebb714b94cf6f80fb112316b1219480fd22562148c",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recipes": {
        "xcb-proto/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/proto/xcb-proto-1.17.0.tar.xz",
            "sha256": "2c1bacd2110f4799f74de6ebb714b94cf6f80fb112316b1219480fd22562148c",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xcb-util": {
      "version": "0.4.1",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-0.4.1.tar.xz",
        "sha256": "5abe3bbbd8e54f0fa3ec945291b7e8fa8cfd3cccc43718f8758430f94126e512",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "xcb-util/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-0.4.1.tar.xz",
            "sha256": "5abe3bbbd8e54f0fa3ec945291b7e8fa8cfd3cccc43718f8758430f94126e512",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xcb-util-image": {
      "version": "0.4.1",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-image-0.4.1.tar.xz",
        "sha256": "ccad8ee5dadb1271fd4727ad14d9bd77a64e505608766c4e98267d9aede40d3d",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "xcb-util-image/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-image-0.4.1.tar.xz",
            "sha256": "ccad8ee5dadb1271fd4727ad14d9bd77a64e505608766c4e98267d9aede40d3d",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xcb-util-keysyms": {
      "version": "0.4.1",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-keysyms-0.4.1.tar.xz",
        "sha256": "7c260a5294412aed429df1da2f8afd3bd07b7cba3fec772fba15a613a6d5c638",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "xcb-util-keysyms/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-keysyms-0.4.1.tar.xz",
            "sha256": "7c260a5294412aed429df1da2f8afd3bd07b7cba3fec772fba15a613a6d5c638",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xcb-util-wm": {
      "version": "0.4.2",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-wm-0.4.2.tar.xz",
        "sha256": "62c34e21d06264687faea7edbf63632c9f04d55e72114aa4a57bb95e4f888a0b",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "xcb-util-wm/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-wm-0.4.2.tar.xz",
            "sha256": "62c34e21d06264687faea7edbf63632c9f04d55e72114aa4a57bb95e4f888a0b",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xcb-util-xrm": {
      "version": "1.3",
      "source": {
        "url": "https://github.com/Airblader/xcb-util-xrm/releases/download/v1.3/xcb-util-xrm-1.3.tar.bz2",
        "sha256": "301cf33701207ea8782d49f4cb6404abd8f2d64e16f242017fd720be7c900c85",
      },
      "upstream_revision": "v1.3",
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "xcb-util-xrm/stages/final": [
          {
            "url": "https://github.com/Airblader/xcb-util-xrm/releases/download/v1.3/xcb-util-xrm-1.3.tar.bz2",
            "sha256": "301cf33701207ea8782d49f4cb6404abd8f2d64e16f242017fd720be7c900c85",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xorg-server": {
      "version": "21.1.25",
      "source": {
        "url": "https://www.x.org/pub/individual/xserver/xorg-server-21.1.25.tar.xz",
        "sha256": "6ad4e3c7b59a309b32c92e5c15ce1267110f9e13f1ac78da62361a628da1a0eb",
      },
      "upstream_revision": None,
      "status": "catalogue-only-source-pin; source-pinned-application-plan",
      "license_scope": "X.Org/MIT-family aggregate; complete COPYING review pending",
      "recorded_on": "2026-10-20",
      "recipes": {},
    },
    "xorgproto": {
      "version": "2026.1",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/proto/xorgproto-2026.1.tar.xz",
        "sha256": "f9bfe4a9ed8c8ab9d2a3b0d49797f046052dadd06b7a8b45dbffaffb137e8290",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recipes": {
        "xorgproto/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/proto/xorgproto-2026.1.tar.xz",
            "sha256": "f9bfe4a9ed8c8ab9d2a3b0d49797f046052dadd06b7a8b45dbffaffb137e8290",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xtrans": {
      "version": "1.6.0",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/xtrans-1.6.0.tar.xz",
        "sha256": "faafea166bf2451a173d9d593352940ec6404145c5d1da5c213423ce4d359e92",
      },
      "upstream_revision": None,
      "status": "reviewed-exact-release-2026-10-10",
      "recorded_on": "2026-10-10",
      "recipes": {
        "xtrans/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/xtrans-1.6.0.tar.xz",
            "sha256": "faafea166bf2451a173d9d593352940ec6404145c5d1da5c213423ce4d359e92",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xz": {
      "version": "5.8.3",
      "source": {
        "url": "https://github.com//tukaani-project/xz/releases/download/v5.8.3/xz-5.8.3.tar.xz",
        "sha256": "fff1ffcf2b0da84d308a14de513a1aa23d4e9aa3464d17e64b9714bfdd0bbfb6",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "xz/stages/temporary": [
          {
            "url": "https://github.com//tukaani-project/xz/releases/download/v5.8.3/xz-5.8.3.tar.xz",
            "sha256": "fff1ffcf2b0da84d308a14de513a1aa23d4e9aa3464d17e64b9714bfdd0bbfb6",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "zlib": {
      "version": "1.3.2",
      "source": {
        "url": "https://zlib.net/fossils/zlib-1.3.2.tar.gz",
        "sha256": "bb329a0a2cd0274d05519d61c667c062e06990d72e125ee2dfa8de64f0119d16",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "zlib/stages/native-environment": [
          {
            "url": "https://zlib.net/fossils/zlib-1.3.2.tar.gz",
            "sha256": "bb329a0a2cd0274d05519d61c667c062e06990d72e125ee2dfa8de64f0119d16",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "zstd": {
      "version": "1.5.7",
      "source": {
        "url": "https://github.com/facebook/zstd/releases/download/v1.5.7/zstd-1.5.7.tar.gz",
        "sha256": "eb33e51f49a15e023950cd7825ca74a4a2b43db8354825ac24fc1b7ee09e6fa3",
      },
      "upstream_revision": None,
      "status": "existing-recipe-pin; upstream-master-review-deferred",
      "recipes": {
        "zstd/stages/final": [
          {
            "url": "https://github.com/facebook/zstd/releases/download/v1.5.7/zstd-1.5.7.tar.gz",
            "sha256": "eb33e51f49a15e023950cd7825ca74a4a2b43db8354825ac24fc1b7ee09e6fa3",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "basic-font": {
      "version": "1.1.3",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/font/font-misc-misc-1.1.3.tar.xz",
        "sha256": "79abe361f58bb21ade9f565898e486300ce1cc621d5285bec26e14b6a8618fed",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "basic-font/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/font/font-misc-misc-1.1.3.tar.xz",
            "sha256": "79abe361f58bb21ade9f565898e486300ce1cc621d5285bec26e14b6a8618fed",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "bdftopcf": {
      "version": "1.1.2",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/util/bdftopcf-1.1.2.tar.xz",
        "sha256": "bc60be5904330faaa3ddd2aed7874bee2f29e4387c245d6787552f067eb0523a",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "bdftopcf/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/util/bdftopcf-1.1.2.tar.xz",
            "sha256": "bc60be5904330faaa3ddd2aed7874bee2f29e4387c245d6787552f067eb0523a",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "cairo": {
      "version": "1.18.4",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://cairographics.org/releases/cairo-1.18.4.tar.xz",
        "sha256": "445ed8208a6e4823de1226a74ca319d3600e83f6369f99b14265006599c32ccb",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "cairo/stages/final": [
          {
            "url": "https://cairographics.org/releases/cairo-1.18.4.tar.xz",
            "sha256": "445ed8208a6e4823de1226a74ca319d3600e83f6369f99b14265006599c32ccb",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "fribidi": {
      "version": "1.0.16",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://github.com/fribidi/fribidi/releases/download/v1.0.16/fribidi-1.0.16.tar.xz",
        "sha256": "1b1cde5b235d40479e91be2f0e88a309e3214c8ab470ec8a2744d82a5a9ea05c",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "fribidi/stages/final": [
          {
            "url": "https://github.com/fribidi/fribidi/releases/download/v1.0.16/fribidi-1.0.16.tar.xz",
            "sha256": "1b1cde5b235d40479e91be2f0e88a309e3214c8ab470ec8a2744d82a5a9ea05c",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "glib": {
      "version": "2.86.5",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://download.gnome.org/sources/glib/2.86/glib-2.86.5.tar.xz",
        "sha256": "ce85a947bb8b3c0204dbeff79aec39bcb46371c6fafb64ba5b8726c71e038d5f",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "glib/stages/final": [
          {
            "url": "https://download.gnome.org/sources/glib/2.86/glib-2.86.5.tar.xz",
            "sha256": "ce85a947bb8b3c0204dbeff79aec39bcb46371c6fafb64ba5b8726c71e038d5f",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "harfbuzz": {
      "version": "11.5.0",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://github.com/harfbuzz/harfbuzz/releases/download/11.5.0/harfbuzz-11.5.0.tar.xz",
        "sha256": "2d30ba45c4c8ec4de661a1002b4f88d0841ff1a3087f34629275f5436d722109",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "harfbuzz/stages/final": [
          {
            "url": "https://github.com/harfbuzz/harfbuzz/releases/download/11.5.0/harfbuzz-11.5.0.tar.xz",
            "sha256": "2d30ba45c4c8ec4de661a1002b4f88d0841ff1a3087f34629275f5436d722109",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXaw": {
      "version": "1.0.16",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXaw-1.0.16.tar.xz",
        "sha256": "731d572b54c708f81e197a6afa8016918e2e06dfd3025e066ca642a5b8c39c8f",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libXaw/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXaw-1.0.16.tar.xz",
            "sha256": "731d572b54c708f81e197a6afa8016918e2e06dfd3025e066ca642a5b8c39c8f",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXft": {
      "version": "2.3.9",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXft-2.3.9.tar.xz",
        "sha256": "60a25b78945ed6932635b3bb1899a517d31df7456e69867ffba27f89ff3976f5",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libXft/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXft-2.3.9.tar.xz",
            "sha256": "60a25b78945ed6932635b3bb1899a517d31df7456e69867ffba27f89ff3976f5",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXmu": {
      "version": "1.2.1",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXmu-1.2.1.tar.xz",
        "sha256": "fcb27793248a39e5fcc5b9c4aec40cc0734b3ca76aac3d7d1c264e7f7e14e8b2",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libXmu/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXmu-1.2.1.tar.xz",
            "sha256": "fcb27793248a39e5fcc5b9c4aec40cc0734b3ca76aac3d7d1c264e7f7e14e8b2",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXpm": {
      "version": "3.5.17",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXpm-3.5.17.tar.xz",
        "sha256": "64b31f81019e7d388c822b0b28af8d51c4622b83f1f0cb6fa3fc95e271226e43",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libXpm/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXpm-3.5.17.tar.xz",
            "sha256": "64b31f81019e7d388c822b0b28af8d51c4622b83f1f0cb6fa3fc95e271226e43",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXrender": {
      "version": "0.9.12",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/lib/libXrender-0.9.12.tar.xz",
        "sha256": "b832128da48b39c8d608224481743403ad1691bf4e554e4be9c174df171d1b97",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libXrender/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/lib/libXrender-0.9.12.tar.xz",
            "sha256": "b832128da48b39c8d608224481743403ad1691bf4e554e4be9c174df171d1b97",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libXxf86vm": {
      "version": "1.1.7",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/libXxf86vm-1.1.7.tar.xz",
        "sha256": "ae50c0f669e0af5a67cc4cd0f54f21d64a64d2660af883e80e95d3fe51b945d8",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libXxf86vm/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/libXxf86vm-1.1.7.tar.xz",
            "sha256": "ae50c0f669e0af5a67cc4cd0f54f21d64a64d2660af883e80e95d3fe51b945d8",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libdrm": {
      "version": "2.4.128",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://dri.freedesktop.org/libdrm/libdrm-2.4.128.tar.xz",
        "sha256": "3bb35db8700c2a0b569f2c6729a53f5495786856b310854c8de57782a22bddac",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libdrm/stages/final": [
          {
            "url": "https://dri.freedesktop.org/libdrm/libdrm-2.4.128.tar.xz",
            "sha256": "3bb35db8700c2a0b569f2c6729a53f5495786856b310854c8de57782a22bddac",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libev": {
      "version": "4.33",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://mirrors.omnios.org/libev/libev-4.33.tar.gz",
        "sha256": "507eb7b8d1015fbec5b935f34ebed15bf346bed04a11ab82b8eee848c4205aea",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libev/stages/final": [
          {
            "url": "https://mirrors.omnios.org/libev/libev-4.33.tar.gz",
            "sha256": "507eb7b8d1015fbec5b935f34ebed15bf346bed04a11ab82b8eee848c4205aea",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libjpeg-turbo": {
      "version": "3.2.0",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://github.com/libjpeg-turbo/libjpeg-turbo/releases/download/3.2.0/libjpeg-turbo-3.2.0.tar.gz",
        "sha256": "6f30092cef9fb839779646608f4ee14ae3cbac989c47fa05e841b0841f09878e",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libjpeg-turbo/stages/final": [
          {
            "url": "https://github.com/libjpeg-turbo/libjpeg-turbo/releases/download/3.2.0/libjpeg-turbo-3.2.0.tar.gz",
            "sha256": "6f30092cef9fb839779646608f4ee14ae3cbac989c47fa05e841b0841f09878e",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libxkbcommon": {
      "version": "1.13.2",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://github.com/lfs-book/libxkbcommon/archive/refs/tags/v1.13.2.tar.gz",
        "sha256": "e5d5eff0ea09d82c44a96aec75c719b6969fdc602da82e6b1c9aa74cac5fd488",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libxkbcommon/stages/final": [
          {
            "url": "https://github.com/lfs-book/libxkbcommon/archive/refs/tags/v1.13.2.tar.gz",
            "sha256": "e5d5eff0ea09d82c44a96aec75c719b6969fdc602da82e6b1c9aa74cac5fd488",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "libxshmfence": {
      "version": "1.3.3",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/libxshmfence-1.3.3.tar.xz",
        "sha256": "d4a4df096aba96fea02c029ee3a44e11a47eb7f7213c1a729be83e85ec3fde10",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "libxshmfence/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/libxshmfence-1.3.3.tar.xz",
            "sha256": "d4a4df096aba96fea02c029ee3a44e11a47eb7f7213c1a729be83e85ec3fde10",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "llvm": {
      "version": "21.1.6",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.6/llvm-21.1.6.src.tar.xz",
        "sha256": "908bce97be0275943414b45af2e2b20e8f6d5d9266fdc120bd59f096ebc547ad",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "llvm/stages/final": [
          {
            "url": "https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.6/llvm-21.1.6.src.tar.xz",
            "sha256": "908bce97be0275943414b45af2e2b20e8f6d5d9266fdc120bd59f096ebc547ad",
            "destination": "upstream",
            "archive": True,
          },
          {
            "url": "https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.6/cmake-21.1.6.src.tar.xz",
            "sha256": "e364f135fa14c343d70cac96f577f44e8e20bf026682f647f8c3c5687a0bebd1",
            "destination": "cmake-input",
            "archive": True,
          },
          {
            "url": "https://github.com/llvm/llvm-project/releases/download/llvmorg-21.1.6/third-party-21.1.6.src.tar.xz",
            "sha256": "8d09dc219cdb3da7dafd2161836aacdd6e02c1a113498ab5f37688599406dc8a",
            "destination": "third-party-input",
            "archive": True,
          },
        ],
      },
    },
    "luit": {
      "version": "1.1.1",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/app/luit-1.1.1.tar.bz2",
        "sha256": "30b0e787cb07a0f504b70f1d6123930522111ce9d4276f6683a69b322b49c636",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "luit/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/app/luit-1.1.1.tar.bz2",
            "sha256": "30b0e787cb07a0f504b70f1d6123930522111ce9d4276f6683a69b322b49c636",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "mako": {
      "version": "1.4.3",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://files.pythonhosted.org/packages/5a/09/e07c4b5579a79f4b16f8d4f29f6c54514ac787c4ad506b8c4f28a0e6b0bf/mako-1.4.3.tar.gz",
        "sha256": "cd6537fe88d5fec315c55c2f8529bc4ce7a9a352ad7db3eeaa6a66e2dd4ec37a",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "mako/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/5a/09/e07c4b5579a79f4b16f8d4f29f6c54514ac787c4ad506b8c4f28a0e6b0bf/mako-1.4.3.tar.gz",
            "sha256": "cd6537fe88d5fec315c55c2f8529bc4ce7a9a352ad7db3eeaa6a66e2dd4ec37a",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "mesa": {
      "version": "25.3.0",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://archive.mesa3d.org/mesa-25.3.0.tar.xz",
        "sha256": "0fd54fea7dbbddb154df05ac752b18621f26d97e27863db3be951417c6abe8ae",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "mesa/stages/final": [
          {
            "url": "https://archive.mesa3d.org/mesa-25.3.0.tar.xz",
            "sha256": "0fd54fea7dbbddb154df05ac752b18621f26d97e27863db3be951417c6abe8ae",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "mesa-demos": {
      "version": "9.0.0",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://archive.mesa3d.org/demos/mesa-demos-9.0.0.tar.xz",
        "sha256": "3046a3d26a7b051af7ebdd257a5f23bfeb160cad6ed952329cdff1e9f1ed496b",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "mesa-demos/stages/final": [
          {
            "url": "https://archive.mesa3d.org/demos/mesa-demos-9.0.0.tar.xz",
            "sha256": "3046a3d26a7b051af7ebdd257a5f23bfeb160cad6ed952329cdff1e9f1ed496b",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "mkfontscale": {
      "version": "1.2.3",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/app/mkfontscale-1.2.3.tar.xz",
        "sha256": "2921cdc344f1acee04bcd6ea1e29565c1308263006e134a9ee38cf9c9d6fe75e",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "mkfontscale/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/app/mkfontscale-1.2.3.tar.xz",
            "sha256": "2921cdc344f1acee04bcd6ea1e29565c1308263006e134a9ee38cf9c9d6fe75e",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "pango": {
      "version": "1.56.4",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://download.gnome.org/sources/pango/1.56/pango-1.56.4.tar.xz",
        "sha256": "17065e2fcc5f5a5bdbffc884c956bfc7c451a96e8c4fb2f8ad837c6413cb5a01",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "pango/stages/final": [
          {
            "url": "https://download.gnome.org/sources/pango/1.56/pango-1.56.4.tar.xz",
            "sha256": "17065e2fcc5f5a5bdbffc884c956bfc7c451a96e8c4fb2f8ad837c6413cb5a01",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "pixman": {
      "version": "0.46.4",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://cairographics.org/releases/pixman-0.46.4.tar.xz",
        "sha256": "a098c33924754ad43f981b740f6d576c70f9ed1006e12221b1845431ebce1239",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "pixman/stages/final": [
          {
            "url": "https://cairographics.org/releases/pixman-0.46.4.tar.xz",
            "sha256": "a098c33924754ad43f981b740f6d576c70f9ed1006e12221b1845431ebce1239",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "pyyaml": {
      "version": "6.0.3",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://files.pythonhosted.org/packages/05/8e/961c0007c59b8dd7729d542c61a4d537767a59645b82a0b521206e1e25c2/pyyaml-6.0.3.tar.gz",
        "sha256": "d76623373421df22fb4cf8817020cbb7ef15c725b9d5e45f17e189bfc384190f",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "pyyaml/stages/final": [
          {
            "url": "https://files.pythonhosted.org/packages/05/8e/961c0007c59b8dd7729d542c61a4d537767a59645b82a0b521206e1e25c2/pyyaml-6.0.3.tar.gz",
            "sha256": "d76623373421df22fb4cf8817020cbb7ef15c725b9d5e45f17e189bfc384190f",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "startup-notification": {
      "version": "0.12",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.freedesktop.org/software/startup-notification/releases/startup-notification-0.12.tar.gz",
        "sha256": "3c391f7e930c583095045cd2d10eb73a64f085c7fde9d260f2652c7cb3cfbe4a",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "startup-notification/stages/final": [
          {
            "url": "https://www.freedesktop.org/software/startup-notification/releases/startup-notification-0.12.tar.gz",
            "sha256": "3c391f7e930c583095045cd2d10eb73a64f085c7fde9d260f2652c7cb3cfbe4a",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "terminus": {
      "version": "4.49.1",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://downloads.sourceforge.net/project/terminus-font/terminus-font-4.49/terminus-font-4.49.1.tar.gz",
        "sha256": "d961c1b781627bf417f9b340693d64fc219e0113ad3a3af1a3424c7aa373ef79",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "terminus/stages/final": [
          {
            "url": "https://downloads.sourceforge.net/project/terminus-font/terminus-font-4.49/terminus-font-4.49.1.tar.gz",
            "sha256": "d961c1b781627bf417f9b340693d64fc219e0113ad3a3af1a3424c7aa373ef79",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xcb-util-cursor": {
      "version": "0.1.6",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-cursor-0.1.6.tar.xz",
        "sha256": "fdeb8bd127873519be5cc70dcd0d3b5d33b667877200f9925a59fdcad8f7a933",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "xcb-util-cursor/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-cursor-0.1.6.tar.xz",
            "sha256": "fdeb8bd127873519be5cc70dcd0d3b5d33b667877200f9925a59fdcad8f7a933",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xcb-util-renderutil": {
      "version": "0.3.10",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-renderutil-0.3.10.tar.xz",
        "sha256": "3e15d4f0e22d8ddbfbb9f5d77db43eacd7a304029bf25a6166cc63caa96d04ba",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "xcb-util-renderutil/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/lib/xcb-util-renderutil-0.3.10.tar.xz",
            "sha256": "3e15d4f0e22d8ddbfbb9f5d77db43eacd7a304029bf25a6166cc63caa96d04ba",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xkbcomp": {
      "version": "1.5.0",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://www.x.org/releases/individual/app/xkbcomp-1.5.0.tar.xz",
        "sha256": "2ac31f26600776db6d9cd79b3fcd272263faebac7eb85fb2f33c7141b8486060",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "xkbcomp/stages/final": [
          {
            "url": "https://www.x.org/releases/individual/app/xkbcomp-1.5.0.tar.xz",
            "sha256": "2ac31f26600776db6d9cd79b3fcd272263faebac7eb85fb2f33c7141b8486060",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xkeyboard-config": {
      "version": "2.48",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://xorg.freedesktop.org/archive/individual/data/xkeyboard-config/xkeyboard-config-2.48.tar.xz",
        "sha256": "b77041324f0109f77161ee43743fe04baa485866af8460d31e476ad3f7648fd5",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "xkeyboard-config/stages/final": [
          {
            "url": "https://xorg.freedesktop.org/archive/individual/data/xkeyboard-config/xkeyboard-config-2.48.tar.xz",
            "sha256": "b77041324f0109f77161ee43743fe04baa485866af8460d31e476ad3f7648fd5",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "xterm": {
      "version": "412",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://invisible-island.net/archives/xterm/xterm-412.tgz",
        "sha256": "b48bc780c1cbc14f6d89269f7e593712af6095876960d650be28b55e5dad65a6",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "xterm/stages/final": [
          {
            "url": "https://invisible-island.net/archives/xterm/xterm-412.tgz",
            "sha256": "b48bc780c1cbc14f6d89269f7e593712af6095876960d650be28b55e5dad65a6",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
    "yajl": {
      "version": "2.1.0",
      "recorded_on": "2026-12-28",
      "source": {
        "url": "https://github.com/lloyd/yajl/archive/refs/tags/2.1.0.tar.gz",
        "sha256": "3fb73364a5a30efe615046d07e6db9d09fd2b41c763c5f7d3bfb121cd5c5ac5a",
      },
      "upstream_revision": None,
      "status": "reviewed-graphical-source-pin; native-build-acceptance-pending",
      "recipes": {
        "yajl/stages/final": [
          {
            "url": "https://github.com/lloyd/yajl/archive/refs/tags/2.1.0.tar.gz",
            "sha256": "3fb73364a5a30efe615046d07e6db9d09fd2b41c763c5f7d3bfb121cd5c5ac5a",
            "destination": "upstream",
            "archive": True,
          },
        ],
      },
    },
  },
  "corrected_on": "2026-10-20",
}
