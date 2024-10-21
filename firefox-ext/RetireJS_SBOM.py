import subprocess
import os
import json
import pandas as pd
import json

from tqdm import tqdm

extensions =[]
vulnerable_ext =[]
allresult = []


def run_trivy_sbom(ext):
    sbom_result = subprocess.run(["trivy", "sbom", f"./sbom/{ext}", "--format", "json", "--output", f"./vulnerabilities/trivy_{ext}"],
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return sbom_result

def combine_sbom_file(files):
    vulnerabilities = []
    # Loop through the contents of the directory
    for file in files:
        ext_id = file[10:][:-9]
        with open(f"./vulnerabilities/{file}", 'r') as file:
            data = json.load(file)
            if "Vulnerabilities" in data['Results'][0]:
                for vulnerability in data['Results'][0]['Vulnerabilities']:
                    vulnerabilities.append({
                        'Library': vulnerability['PkgName'],
                        'Vulnerability': vulnerability['VulnerabilityID'],
                        'Severity': vulnerability['Severity'],
                        'Status': vulnerability['Status'],
                        'InstalledVersion': vulnerability['InstalledVersion'],
                        'FixedVersion': vulnerability['FixedVersion'],
                        'Title': vulnerability['Title'],
                        'ExtensionID': ext_id,
                    })
    # Create DataFrame
    df = pd.DataFrame(vulnerabilities)
    # Save DataFrame to CSV
    df.to_csv('vulnerabilities_sbom.csv', index=False)
    return df