

from setuptools import setup
from Cython.Build import cythonize
import numpy as np

setup(name = 'Vengeance a Chicago', ext_modules=cythonize("*.pyx"),include_dirs=[np.get_include()])