import json
from datetime import datetime
import matplotlib.pyplot as plt
import numpy as np
import re
from collections import Counter, defaultdict

# Load the JSON data
with open('./data/firefox/data.json', 'r') as file:
    data = json.load(file)

# Define the current date
current_date = datetime(2024, 7, 23)

# Define the current date
current_date = datetime(2024, 7, 23)

# Initialize a list to store time differences
time_differences = []

# Extract the last update dates and compute the time differences
for ext in data.values():
    last_update_date = datetime.strptime(ext['last_update'], '%b %d, %Y')
    time_diff = (current_date - last_update_date).days
    time_differences.append(time_diff)

# Define bins for time differences
bins = {
    '3 months': 90,
    '12 months': 365,
    '2 years': 365*2,
    '3 years': 365*3,
    '4 years': 365*4,
    '5 years': 365*5,
    '6 years': 365*6,
    '7 years': 365*7
}

# Count frequencies
histogram = {bin_name: 0 for bin_name in bins}

for diff in time_differences:
    for bin_name, threshold in bins.items():
        if diff <= threshold:
            histogram[bin_name] += 1
            break

# Prepare data for plotting
labels = list(histogram.keys())
values = list(histogram.values())

# Plot the distribution
plt.figure(figsize=(12, 8))
bars = plt.bar(labels, values, color='skyblue')

# Annotate bars with the number of samples
for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2, yval + 0.02 * max(values), int(yval), 
             ha='center', va='bottom')

plt.xlabel('Time since last update')
plt.ylabel('Number of Extensions')
plt.xticks(rotation=45, ha='right')
plt.tight_layout()
plt.savefig("./analysis-results/update-frequency.png")

# Extract user amounts and calculate CDF
user_amounts = np.array([ext['users_amount'] for ext in data.values()])
sorted_amounts = np.sort(user_amounts)
cdf = np.arange(1, len(sorted_amounts) + 1) / len(sorted_amounts)

# Plot CDF
plt.figure(figsize=(12, 8))
plt.plot(sorted_amounts, cdf, marker='.', linestyle='none', color='skyblue')
plt.xscale('log')  # Log scale for x-axis
plt.xlabel('Number of Users (log scale)')
plt.ylabel('CDF')
plt.title('Cumulative Distribution Function of Browser Extensions by Number of Users')
plt.tight_layout()
plt.savefig("./analysis-results/user-distribution-cdf.png")

# Define a function to categorize permissions
def categorize_permission(permission):
    if re.search(r'Access your data for .*', permission):
        return 'Access your data for a specific website'
    return permission

# Initialize dictionaries to count extensions for required and optional permissions
required_permission_counts = defaultdict(int)
optional_permission_counts = defaultdict(int)

# Collect and categorize permissions, counting extensions
for ext in data.values():
    unique_required_perms = set(categorize_permission(perm) for perm in ext['permissions']['required'])
    unique_optional_perms = set(categorize_permission(perm) for perm in ext['permissions']['optional'])
    
    for perm in unique_required_perms:
        required_permission_counts[perm] += 1
    for perm in unique_optional_perms:
        optional_permission_counts[perm] += 1

# Combine required and optional counts into a single dictionary
all_permissions = set(required_permission_counts.keys()).union(set(optional_permission_counts.keys()))
permission_counts = {perm: [required_permission_counts.get(perm, 0), optional_permission_counts.get(perm, 0)] for perm in all_permissions}

# Sort categories by the total count in decreasing order
sorted_permission_counts = dict(sorted(permission_counts.items(), key=lambda item: sum(item[1]), reverse=True))

# Prepare data for plotting
labels = list(sorted_permission_counts.keys())
required_counts = [counts[0] for counts in sorted_permission_counts.values()]
optional_counts = [counts[1] for counts in sorted_permission_counts.values()]

# Plot horizontal bar chart with a hue between required and optional permissions
plt.figure(figsize=(22, 10))
bar_width = 0.4
r1 = range(len(labels))
r2 = [x + bar_width for x in r1]

bars1 = plt.barh(r1, required_counts, color='skyblue', edgecolor='black', height=bar_width, label='Required')
bars2 = plt.barh(r2, optional_counts, color='lightcoral', edgecolor='black', height=bar_width, label='Optional')
# Annotate bars with the number of samples
for bars in (bars1, bars2):
    for bar in bars:
        width = bar.get_width()
        plt.text(width + 0.02 * width, bar.get_y() + bar.get_height()/2,
                 int(width), ha='left', va='center')
plt.xlabel('Number of Extensions')
plt.ylabel('Permission Categories')
plt.yticks([r + bar_width/2 for r in range(len(labels))], labels)
plt.legend()

plt.tight_layout()
plt.savefig("./analysis-results/permission-distribution-hue.png")

# Extract badges and count occurrences
badges = [ext['badge'] for ext in data.values()]

# Replace badge labels
badge_replacements = {
    'N/A': 'Not Audited',
    'In House Production': 'Developed by Mozilla',
    'Recommended': 'Security Audited'
}
badges = [badge_replacements.get(badge, badge) for badge in badges]

# Count occurrences
badge_counts = Counter(badges)

# Sort badges by count in decreasing order
sorted_badge_counts = dict(sorted(badge_counts.items(), key=lambda item: item[1], reverse=True))

# Plot horizontal bar chart with log-scaled x-axis
plt.figure(figsize=(23, 8))
bars = plt.barh(list(sorted_badge_counts.keys()), list(sorted_badge_counts.values()), color='skyblue')
plt.xscale('log')

# Annotate bars with the number of samples
for bar in bars:
    width = bar.get_width()
    plt.text(width + 0.02 * width, bar.get_y() + bar.get_height()/2,
             int(width), ha='left', va='center')

plt.xlabel('Number of Extensions (log scale)')
plt.tight_layout()
plt.savefig("./analysis-results/badge-distribution.png")