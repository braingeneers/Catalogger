import pandas as pd
import matplotlib.pyplot as plt
from catalogger.Loaders import AcqmLoader
import numpy as np
import os
from IPython import embed

# Load the catalog (update the path as needed)
catalog = pd.read_csv('../../catalog_baseline.csv')

# Set your basepath (update as needed)
basepath = '/Volumes/hunter_ssd/sakura_ephys_data/recs_low_isi'  # <-- update to your actual data path

# Instantiate the loader
loader = AcqmLoader(basepath=basepath, catalog=catalog)

# Update the catalog with spike data (optional, only if not already done)
loader.update_catalog(gen_metrics=True, min_units=5)


# drop the column 'data_obj'
catalog_metrics = catalog.drop(columns=['data_obj'], errors='ignore')

# download the catalog to save path 
save_path = '/Users/hunterschweiger/Downloads'
catalog_metrics.to_csv(os.path.join(save_path, 'catalog_metrics.csv'), index=False)