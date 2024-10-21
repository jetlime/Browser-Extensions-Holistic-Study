import subprocess
import os
import json
import pandas as pd
import json

from tqdm import tqdm

extensions =[]
vulnerable_ext =[]
allresult = []
    
def run_retirejs(filename):
    target_path = os.path.join("tmp_source_code",filename)
    ext_id = filename.split(".")[0]
    try:
        # Run Retire.js on the specified file pickle file
        result = subprocess.run(['retire', "--path", target_path, "--outputformat", "json",  "--exitwith","0",], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        print(result)
        fileext = os.path.join("vulnerabilities",ext_id+".json")
        if result.stdout:
            if result.stderr:
                print(result.stderr)
            result_json = json.loads(result.stdout)
            if result_json["data"]:
                print(result_json)
                with open(fileext, 'w') as fileout:
                    fileout.write(result.stdout)
                    vulnerable_ext.append(fileext)
    except FileNotFoundError as e:
        print(f"An error occurred: {e}")

def run_trivy_sbom(ext):
    path_ext = os.path.join("sbom",ext)       
    # Run trivy sbom
    sbom_file =  os.path.join("vulnerabilities",f'trivy_{ext}')
    sbom_result = subprocess.run(["docker", "run", "aquasec/trivy", "sbom", ext, "--format", "json", "--output", sbom_file],
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, shell=True, text=True)
    print(sbom_result)

def combine_sbom_file(files):
    vulnerabilities = []
    # Loop through the contents of the directory
    for vulnerability_report_file in tqdm(files):
        full_path = os.path.join('vulnerabilities', vulnerability_report_file)

        ext_id = vulnerability_report_file[:-9][4:]

        with open(full_path, 'r') as file:
            data = json.load(file)
            data = data['data']
            for file_result in data:
                for result in file_result['results']:
                    affected_package = result["component"]
                    affected_package_version = result["version"]
                    for vulnerability in result['vulnerabilities']:
                        vulnerabilities.append({
                            'ExtensionID': ext_id,
                            'Library': affected_package,
                            "Version": affected_package_version,
                            'CVE': ",".join(vulnerability['identifiers']['CVE']) if 'CVE' in vulnerability['identifiers']  else None,
                            'CWE': ",".join(vulnerability['cwe']) if 'cwe' in vulnerability else None,
                            'Severity': vulnerability['severity'],
                            'ExistingSinceVersion': vulnerability['atOrAbove'] if 'arOrAbove' in vulnerability else None,
                            'FixedVersion': vulnerability['below'],
                            'Summary': vulnerability['identifiers']['summary'] if 'summary' in vulnerability['identifiers'] else None,
                        })
    # Create DataFrame
    df = pd.DataFrame(vulnerabilities)
    # Save DataFrame to CSV
    df.to_csv('vulnerabilities_sbom.csv', index=False)
    return df