# The sole purpose of this file is to create a wheel
# that will be scanned by JFrog security tool XRay.
# The wheel is only built on releases.
import os
import sys

from setuptools import setup


def get_requirements():
    lib_folder = os.path.dirname(os.path.realpath(__file__))
    requirement_path = lib_folder + "/requirements.txt"
    install_requires = []
    with open(requirement_path) as f:
        install_requires = f.read().splitlines()
    return install_requires


def get_git_version():
    if "--version" in sys.argv:
        version = sys.argv.pop(sys.argv.index("--version") + 1)
        print("Using provided version {}".format(version))
        sys.argv.remove("--version")
        return version
    else:
        return "0.0.0.0"  # nosec


setup(
    name="<app_name>",
    version=get_git_version(),
    url="https://github.com/inventure/Atlas_<repository>",
    packages=[
        "app",
    ],
    install_requires=get_requirements(),
    include_package_data=True,
)
