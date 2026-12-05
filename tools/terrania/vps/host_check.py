"""Read-only admission check for the one-shot Terrania CPU smoke container."""
import argparse
import json
import platform
import re
import shutil
from pathlib import Path

MIB = 1024 ** 2
GIB = 1024 ** 3


def assess(meminfo, cpuinfo, machine, free_bytes):
    match = re.search(r'^MemAvailable:\s+(\d+)\s+kB\s*$', meminfo, re.M)
    available = int(match.group(1)) * 1024 if match else 0
    flags = [set(line.split(':', 1)[1].split()) for line in cpuinfo.splitlines() if line.startswith('flags') and ':' in line]
    checks = {
        'linuxX64': machine.lower() in ('x86_64', 'amd64'),
        'sse42': bool(flags) and all('sse4_2' in f for f in flags),
        'memoryHeadroom': available >= 2304 * MIB,
        'diskHeadroom': free_bytes >= 5 * GIB,
    }
    return {'contract': 'CH_TERRANIA_VPS_ADMISSION_V1', 'status': 'pass' if all(checks.values()) else 'blocked',
            'checks': checks, 'availableMiB': available // MIB, 'freeDiskMiB': free_bytes // MIB}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--docker-root', required=True, type=Path, help='Actual Docker data root, as reported by docker info')
    args = parser.parse_args()
    if platform.system() != 'Linux':
        raise SystemExit('Linux host required')
    result = assess(Path('/proc/meminfo').read_text(), Path('/proc/cpuinfo').read_text(), platform.machine(), shutil.disk_usage(args.docker_root).free)
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'pass' else 1


if __name__ == '__main__':
    raise SystemExit(main())
