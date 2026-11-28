"""Run the frozen ownership and idle checks with the immediate predecessor's launcher name."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys


def main(implementation,receipt,launcher,output):
    spec=spec_from_file_location("frozen_handoff",implementation)
    module=module_from_spec(spec)
    spec.loader.exec_module(module)
    module.CONTROLLERS={"serve_m2.sh"}
    module.main(receipt,launcher,output)


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
