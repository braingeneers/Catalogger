"""
Catalogger - Package for loading and analyzing HD-MEA recordings.

This package provides loaders and utilities for working with high-density
microelectrode array (HD-MEA) recordings, with support for cataloged metadata.
"""

__version__ = "0.1.0"

# Import main classes for convenient access
from catalogger.Loaders import AcqmLoader, DrugLoader

# Define what gets exported with "from catalogger import *"
__all__ = [
    "AcqmLoader",
    "DrugLoader",
    "get_catalog_baseline_path",
]

import os

def get_catalog_baseline_path():
    """
    Get the absolute path to the catalog_baseline.csv file included with the package.
    
    Returns:
        str: Absolute path to catalog_baseline.csv
    
    Example:
        >>> from catalogger import get_catalog_baseline_path
        >>> import pandas as pd
        >>> df = pd.read_csv(get_catalog_baseline_path())
    """
    package_dir = os.path.dirname(os.path.abspath(__file__))
    # The catalog_baseline.csv is in the parent directory (Catalogger/)
    return os.path.join(os.path.dirname(package_dir), 'catalog_baseline.csv')
