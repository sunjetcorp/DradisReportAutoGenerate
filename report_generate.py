import requests
import urllib3
import time
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Suppress SSL warnings (equivalent to -k flag)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://10.1.99.51"

def get_headers():
    api_key = os.getenv("DRADIS_API_KEY")
    project_id = os.getenv("DRADIS_PROJECT_ID")

    if not api_key:
        raise ValueError("DRADIS_API_KEY not found in .env file")
    if not project_id:
        raise ValueError("DRADIS_PROJECT_ID not found in .env file")

    return {
        "Authorization": f'Token token="{api_key}"',
        "Dradis-Project-Id": project_id
    }


def submit_report():
    headers = get_headers()
    url = f"{BASE_URL}/pro/api/report"
    data = {
        "exporter": "word",
        "scope": "published",
        "template": "2026_external_word_template_copy-02.docm"
    }

    print("Submitting report generation request...")
    response = requests.post(url, headers=headers, data=data, verify=False)

    print(f"Status Code: {response.status_code} {response.reason}")

    try:
        json_response = response.json()
        print("\nResponse Fields:")
        for key, value in json_response.items():
            print(f"  {key}: {value}")

        report_id = json_response.get("job_id")
        if not report_id:
            print("\nERROR: No report_id found in response.")
        return report_id

    except ValueError:
        print("\nERROR: Could not parse response as JSON:")
        print(response.text)
        return None


def poll_job_status(report_id, interval=5):
    headers = get_headers()
    url = f"{BASE_URL}/pro/api/report/{report_id}"
    print(f"\nPolling job status for report_id: {report_id}")

    while True:
        response = requests.get(url, headers=headers, verify=False)

        try:
            json_response = response.json()
            state = json_response.get("state", "unknown")
            print(f"  Job state: {state}")

            if state == "completed":
                print("\nReport generation completed!")
                print("\nFinal Response Fields:")
                for key, value in json_response.items():
                    print(f"  {key}: {value}")
                return True

            elif state in ("failed", "error"):
                print(f"\nERROR: Job failed with state '{state}'")
                print("\nFull Response:")
                for key, value in json_response.items():
                    print(f"  {key}: {value}")
                return False

        except ValueError:
            print(f"  ERROR: Could not parse status response: {response.text}")
            return False

        time.sleep(interval)


def download_report(report_id):
    headers = get_headers()
    url = f"{BASE_URL}/pro/api/report/{report_id}/download"

    print(f"\nDownloading report from: {url}")

    response = requests.get(url, headers=headers, verify=False, stream=True)

    if response.status_code != 200:
        print(f"ERROR: Download failed with status {response.status_code} {response.reason}")
        return

    # Extract filename from Content-Disposition header, truncating at first .docm
    filename = None
    content_disposition = response.headers.get("Content-Disposition", "")
    print(f"Content-Disposition: {content_disposition}")

    if "filename=" in content_disposition:
        raw_filename = content_disposition.split("filename=")[-1].strip().strip('"')
        docm_index = raw_filename.lower().find(".docm")
        if docm_index != -1:
            filename = raw_filename[:docm_index] + ".docm"

    if not filename:
        filename = f"report_{report_id}.docm"

    # Save to current working directory
    output_path = os.path.join(os.getcwd(), filename)

    with open(output_path, "wb") as f:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                f.write(chunk)

    file_size = os.path.getsize(output_path)
    print(f"Report saved to: {output_path}")
    print(f"File size: {file_size:,} bytes")


if __name__ == "__main__":
    try:
        report_id = submit_report()

        if report_id:
            completed = poll_job_status(report_id, interval=5)

            if completed:
                download_report(report_id)

    except ValueError as e:
        print(f"Configuration error: {e}")