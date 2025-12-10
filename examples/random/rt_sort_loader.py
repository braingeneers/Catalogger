import pandas as pd
import numpy as np
import pickle
import glob

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

from pathlib import Path
import spikedata
from spikedata.spikedata import SpikeData
from IPython import embed
from braindance.core.spikesorter.rt_sort import RTSort
import torch


# # --------------Function for loading trains from rt sort object on a non-cuda device--------------- #
# _original_torch_load = torch.load  # Save the original torch.load

# def cpu_load(*args, **kwargs):
#     kwargs['map_location'] = 'cpu'
#     kwargs['weights_only'] = False
#     return _original_torch_load(*args, **kwargs)

# torch.load = cpu_load
# # ----------------------------- #

# pkl = '/Users/hunterschweiger/Downloads/exp1_spike_data.pkl'
# pkl1 = '/Users/hunterschweiger/Downloads/exp1_cont_spike_data.pkl'
# exp1_pkl = '/Users/hunterschweiger/Downloads/exp1_cont_1_spike_data.pkl'
exp1_pkl = '/Users/hunterschweiger/Downloads/exp1_cont_53_spike_data.pkl'

# just load the exp1_pkl file for now
with open(exp1_pkl, 'rb') as f:
    sd = pickle.load(f)

embed()



# # Load all three pickle files
# spike_data_list = []
# file_paths = [pkl, pkl1, exp1_pkl]
# file_names = ['exp1_spike_data', 'exp1_cont_spike_data', 'exp1_cont_1_spike_data']

# for i, file_path in enumerate(file_paths):
#     try:
#         with open(file_path, 'rb') as f:
#             data = pickle.load(f)
#         spike_data_list.append(data)
#         print(f"Loaded {file_names[i]}: Type = {type(data)}")
#         if hasattr(data, 'train'):
#             print(f"  Number of neurons: {len(data.train)}")
#             print(f"  Recording length: {data.length} ms")
#             print(f"  Total spikes: {sum(len(train) for train in data.train)}")
#     except Exception as e:
#         print(f"Error loading {file_names[i]}: {e}")

# # Concatenate the recordings sequentially using the append method
# if len(spike_data_list) >= 2:
#     # Start with the first recording
#     concatenated_sd = spike_data_list[0]
    
#     # Track recording boundaries for visualization (no gaps)
#     recording_lengths = [spike_data_list[0].length]
    
#     # Add each subsequent recording without gaps
#     for i in range(1, len(spike_data_list)):
#         concatenated_sd = concatenated_sd.append(spike_data_list[i], offset=0)
#         recording_lengths.append(spike_data_list[i].length)
#         print(f"After adding recording {i+1}, total length: {concatenated_sd.length} ms")

#     # Use the concatenated data for analysis
#     sd = concatenated_sd
# else:
#     # Fallback to single recording if concatenation fails
#     sd = spike_data_list[0] if spike_data_list else None
#     recording_lengths = [sd.length] if sd else []

# if sd is None:
#     print("No valid spike data loaded!")
#     exit()

# Debug: check final concatenated data
print(f"\nFinal concatenated data:")
print(f"Type: {type(sd)}")
print(f"Number of neurons: {len(sd.train)}")
print(f"Total recording length: {sd.length} ms")
print(f"Total spikes: {sum(len(train) for train in sd.train)}")

# Extract and examine artifact times from each recording
print("\n" + "="*60)
print("ARTIFACT TIMES ANALYSIS")
print("="*60)

def extract_and_normalize_artifacts(spike_data_list, file_names):
    """
    Extract artifact times from each recording and normalize them to the concatenated timeline.
    
    Args:
        spike_data_list: List of SpikeData objects
        file_names: List of corresponding filenames
    
    Returns:
        all_artifact_times: List of artifact times in seconds, normalized to concatenated timeline
    """
    all_artifact_times = []
    cumulative_time = 0  # Track cumulative time in ms
    
    for i, (spike_data, filename) in enumerate(zip(spike_data_list, file_names)):
        print(f"\n--- Recording {i+1}: {filename} ---")
        print(f"Recording length: {spike_data.length} ms")
        print(f"Cumulative time offset: {cumulative_time} ms")
        
        # Check for artifacts in this recording
        artifacts_found = 0
        if hasattr(spike_data, 'metadata') and 'artifact_times' in spike_data.metadata:
            artifact_times = spike_data.metadata['artifact_times']
            print(f"Artifact times type: {type(artifact_times)}")
            print(f"Number of artifacts: {len(artifact_times)}")
            
            if len(artifact_times) > 0:
                print(f"Original artifact times (ms): {artifact_times}")
                print(f"Range: {artifact_times.min():.2f} to {artifact_times.max():.2f} ms")
                
                # Normalize artifact times to concatenated timeline
                # Add cumulative time offset from all previous recordings
                normalized_artifact_times = artifact_times + cumulative_time
                print(f"Normalized artifact times (ms): {normalized_artifact_times}")
                print(f"Normalized range: {normalized_artifact_times.min():.2f} to {normalized_artifact_times.max():.2f} ms")
                
                # Convert to seconds for visualization
                artifact_times_sec = normalized_artifact_times / 1000
                all_artifact_times.extend(artifact_times_sec)
                artifacts_found = len(artifact_times)
                
                print(f"Added {artifacts_found} artifacts to concatenated timeline")
            else:
                print("Empty artifact array - no artifacts in this recording")
        else:
            print("No artifact_times found in metadata")
        
        # Update cumulative time for next recording
        cumulative_time += spike_data.length
        print(f"Recording {i+1} summary: {artifacts_found} artifacts, ends at {cumulative_time} ms")
    
    return all_artifact_times

# Extract normalized artifact times
artifact_times_for_plot = extract_and_normalize_artifacts(spike_data_list, file_names)

print(f"\n" + "="*60)
print("ARTIFACT SUMMARY")
print("="*60)
print(f"Total artifacts across all recordings: {len(artifact_times_for_plot)}")

if artifact_times_for_plot:
    print(f"Artifact times range in concatenated timeline: {min(artifact_times_for_plot):.2f}s to {max(artifact_times_for_plot):.2f}s")
    print(f"Total concatenated recording length: {sd.length/1000:.2f}s")
    
    # Verify artifacts fall within recording boundaries
    for i, artifact_time in enumerate(artifact_times_for_plot):
        # Determine which recording this artifact belongs to
        cumulative = 0
        for j, length in enumerate(recording_lengths):
            if artifact_time <= (cumulative + length) / 1000:
                print(f"Artifact {i+1} at {artifact_time:.2f}s belongs to recording {j+1}")
                break
            cumulative += length
else:
    print("No artifacts to plot")

# Detailed breakdown by recording
print(f"\nRecording breakdown:")
cumulative = 0
for i, (spike_data, filename) in enumerate(zip(spike_data_list, file_names)):
    artifact_count = 0
    if hasattr(spike_data, 'metadata') and 'artifact_times' in spike_data.metadata:
        artifact_count = len(spike_data.metadata['artifact_times'])
    
    start_time = cumulative / 1000
    end_time = (cumulative + spike_data.length) / 1000
    print(f"  Recording {i+1} ({filename}): {artifact_count} artifacts")
    print(f"    Time range in concatenated timeline: {start_time:.2f}s to {end_time:.2f}s")
    cumulative += spike_data.length


print(f"\nTotal artifacts across all recordings: {len(artifact_times_for_plot)}")

# Debug: check final concatenated data
print(f"\nFinal concatenated data:")
print(f"Type: {type(sd)}")
print(f"Number of neurons: {len(sd.train)}")
print(f"Total recording length: {sd.length} ms")
print(f"Total spikes: {sum(len(train) for train in sd.train)}")

embed()




# Create a comprehensive visualization
fig, ax1 = plt.subplots(1, 1, figsize=(20, 8))

# Define darker colors for each recording background
colors = ['steelblue', 'forestgreen', 'goldenrod', 'firebrick', 'mediumorchid']

# Calculate recording boundaries (convert to seconds)
recording_boundaries = []
current_time = 0
for i, length in enumerate(recording_lengths):
    start_time = current_time / 1000  # Convert to seconds
    end_time = (current_time + length) / 1000  # Convert to seconds
    recording_boundaries.append((start_time, end_time, colors[i % len(colors)]))
    current_time += length

# Add colored backgrounds for each recording
for start, end, color in recording_boundaries:
    ax1.axvspan(start, end, alpha=0.4, color=color, label=f'Recording {recording_boundaries.index((start, end, color)) + 1}')

# Add artifact time markers
if artifact_times_for_plot:
    for artifact_time in artifact_times_for_plot:
        ax1.axvline(artifact_time, color='orange', linestyle=':', alpha=0.8, linewidth=1.5)
    # Add legend entry for artifacts (only add once) - use a dummy line
    ax1.plot([], [], color='orange', linestyle=':', alpha=0.8, linewidth=1.5, label='Artifacts')

# ULTRA-FAST: Use scatter plot with vertical line markers
print("Creating optimized spike raster with scatter plot...")
idces, times = sd.idces_times()
print(f"Total spikes to plot: {len(times)}")

# Plot all spikes at once using scatter with vertical line markers
ax1.scatter(times/1000, idces, s=0.5, color='black', alpha=0.7, marker='|')

ax1.set_xlabel('Time (s)')
ax1.set_ylabel('Neuron')
ax1.set_title('Complete Spike Train Raster with Population Firing Rate (All Recordings Concatenated)')
ax1.grid(True, alpha=0.3)
ax1.legend(loc='upper left')

# Create secondary y-axis for population firing rate
ax2 = ax1.twinx()
bin_size = 100  # ms
bins, pop_rate = sd.population_firing_rate(bin_size=bin_size, w=5, average=True)

# Convert population firing rate to Hz (spikes/ms/neuron * 1000 = spikes/s/neuron)
pop_rate_hz = pop_rate * 1000

ax2.plot(bins[:-1] / 1000, pop_rate_hz, linewidth=2, color='red', alpha=0.7, label='Population Rate')
ax2.set_ylabel('Population Firing Rate (Hz/neuron)', color='red')
ax2.tick_params(axis='y', labelcolor='red')
ax2.legend(loc='upper right')

plt.tight_layout()
plt.show()


# eee
idces, times = sd.idces_times()

plt.scatter(times/1000, idces, s=1, color='black', alpha=0.5, marker = '|')
plt.show()

# Separate STTC matrix plots for each recording
fig_sttc, axes_sttc = plt.subplots(1, 3, figsize=(24, 8))

for i, (spike_data, ax) in enumerate(zip(spike_data_list, axes_sttc)):
    sttc_matrix = spike_data.spike_time_tilings(delt=20.0)
    im = ax.imshow(sttc_matrix, aspect='auto', cmap='viridis', interpolation='nearest')
    plt.colorbar(im, ax=ax, label='STTC')
    ax.set_xlabel('Neuron')
    ax.set_ylabel('Neuron')
    ax.set_title(f'STTC Matrix - {file_names[i]}')

plt.tight_layout()
plt.show()




# In [46]: sd[[2,3]]
# Out[46]: <spikedata.spikedata.SpikeData at 0x16552d0c0>

# In [47]: sd[[2,3]].N
# Out[47]: 2

# In [48]: sd[[2,3,15]].N
# Out[48]: 3

# In [49]: sd[100:300]
# Out[49]: <spikedata.spikedata.SpikeData at 0x16559fb80>

# In [50]: sd[100:300].length
# Out[50]: 200

# In [51]: a = np.arange(0,sd.length, 60*1000)

# In [52]: a
# Out[52]: 
# array([      0.,   60000.,  120000.,  180000.,  240000.,  300000.,
#         360000.,  420000.,  480000.,  540000.,  600000.,  660000.,
#         720000.,  780000.,  840000.,  900000.,  960000., 1020000.,
#        1080000., 1140000., 1200000., 1260000., 1320000., 1380000.,
#        1440000., 1500000., 1560000., 1620000., 1680000., 1740000.,
#        1800000., 1860000., 1920000., 1980000., 2040000., 2100000.,
#        2160000., 2220000., 2280000., 2340000., 2400000., 2460000.,
#        2520000., 2580000., 2640000., 2700000., 2760000., 2820000.,
#        2880000., 2940000., 3000000., 3060000., 3120000., 3180000.])

# In [53]: sttcs = []
#     ...: for i in a:
#     ...:     sttc = sd[i:i+60*1000].spike_time_tilings()
#     ...:     sttcs.append(sttc)



# just do one raster for testing but include the artifact times
# Extract spike indices and times for raster plot
idces, times = sd.idces_times()

# Extract artifact times from the loaded spike data
artifact_times = []
if hasattr(sd, 'metadata') and 'artifact_times' in sd.metadata:
    artifact_times = sd.metadata['artifact_times'] / 1000  # Convert to seconds
    print(f"Found {len(artifact_times)} artifact times")
else:
    print("No artifact times found in metadata")

# Create a raster plot
plt.figure(figsize=(20, 8))
plt.scatter(times / 1000, idces, s=0.5, color='black', alpha=0.7, marker='|')
# Add artifact times as vertical lines          
for artifact_time in artifact_times:
    plt.axvline(artifact_time, color='orange', linestyle=':', alpha=0.8, linewidth=1.5)
plt.xlabel('Time (s)')
plt.ylabel('Neuron')
plt.title('Spike Train Raster with Artifact Times')
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()
