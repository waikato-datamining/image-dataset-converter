from setuptools import setup, find_namespace_packages


def _read(f):
    """
    Reads in the content of the file.
    :param f: the file to read
    :type f: str
    :return: the content
    :rtype: str
    """
    return open(f, 'rb').read()


setup(
    name="image_dataset_converter",
    description="Python3 library for converting between various image annotation dataset formats.",
    long_description=(
            _read('DESCRIPTION.rst') + b'\n' +
            _read('CHANGES.rst')).decode('utf-8'),
    url="https://github.com/waikato-datamining/image-dataset-converter",
    classifiers=[
        'Development Status :: 4 - Beta',
        'Topic :: Scientific/Engineering :: Artificial Intelligence',
        'Topic :: Scientific/Engineering :: Image Processing',
    ],
    license='MIT License',
    package_dir={
        '': 'src'
    },
    packages=find_namespace_packages(where='src'),
    install_requires=[
        "setuptools",
        "seppl>=0.3.1",
        "kasperl>=0.0.2",
        "wai_logging",
        "wai_common>=0.0.45",
        "pillow>=10.3.0",
        "matplotlib",
        "imagesize",
        "fast_opex>=0.0.4",
        "defusedxml",
        "numpy",
        "shapely",
        "python_image_complete",
        "simple_palette_utils",
        "opencv-python",
        "pycocotools",
        "pyyaml",
    ],
    version="0.1.0",
    author='Peter Reutemann',
    author_email='fracpete@waikato.ac.nz',
    entry_points={
        "console_scripts": [
            "idc-convert=idc.tool.convert:sys_main",
            "idc-exec=idc.tool.exec:sys_main",
            "idc-find=idc.tool.find:sys_main",
            "idc-help=idc.tool.help:sys_main",
            "idc-registry=idc.registry:sys_main",
            "idc-test-generator=idc.tool.test_generator:sys_main",
            "idc-layer-segments=idc.tool.layer_segments:sys_main",
        ],
        "class_lister": [
            "idc=idc.class_lister",
        ],
    },
)
