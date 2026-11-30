from __future__ import annotations

import os
from pathlib import Path
import sys

from pybind11.setup_helpers import Pybind11Extension, build_ext
from setuptools import setup


include_dirs = ["reppa/include"]

boost_include_dir = os.environ.get("BOOST_INCLUDEDIR")
if boost_include_dir:
    include_dirs.append(boost_include_dir)
else:
    environment_include = Path(sys.prefix) / "include"
    boost_header = (
        environment_include
        / "boost"
        / "multiprecision"
        / "cpp_int.hpp"
    )
    if boost_header.is_file():
        include_dirs.append(str(environment_include))


setup(
    ext_modules=[
        Pybind11Extension(
            "reppa._core",
            [
                "reppa/src/module.cpp",
                "reppa/src/problem.cpp",
                "reppa/src/rpr.cpp",
            ],
            include_dirs=include_dirs,
            extra_compile_args=["-O3", "-fopenmp"],
            extra_link_args=["-fopenmp"],
            cxx_std=20,
        )
    ],
    cmdclass={"build_ext": build_ext},
    zip_safe=False,
)
