cxd ~/cen5086-logintrace
git pull --rebase origin main &&

cat > README.md <<'EOF'

# LoginTrace
Final Project for CEN5086, Section 001 - Cloud Computing

Student: Jose Marrero

Z Number: 23816617

Demo Presentation URL: https://youtu.be/5KshEgaNAkA

## What is LoginTrace?

LoginTrace monitors authentication logs and alerts if a user fails to login three times within five minutes using the same IP address. It also monitors for successful logins within five minutes of the last failed attempt.

The purpose of this application is to assist with identifying potentially malicious login attempts which may need to be escalated.

## Cloud architecture
Logs are fetched from Google Cloud Storage by a Google Compute Engine VM where run_job.py is located. run_job.py also triggers log analysis on mcp_server.py.

TheVM’s service account is granted Storage Object Viewer role to be able to download the logs for analysis.

## Software and Cloud Services used

- Google Cloud Platform
- Google Compute Engine
- Google Cloud Storage
- Identity and Access Management (IAM)
- Python
- FastMCP
- Docker
- uv

## Project files

| File | Purpose |

| --- | --- |

| mcp_server.py | Reads authentication logs and identifies suspicious activity |

| run_job.py | Executes both log analysis tools |

| pyproject.toml | Contains project dependencies |

| uv.lock | Maintains consistent dependency versions |

| Dockerfile | Contains instructions for building the Docker image |

## How to run the application

From the project directory of a VM with uv installed and read access to the Cloud Storage bucket, execute the following command.

```bash

LOGINTRACE_LOG_URI="gs://cen5086-logintrace-2026-jm/sample_auth.jsonl" \

"$HOME/.local/bin/uv" run --locked python run_job.py

```
## Test results

| Test | Observed result |

| --- | --- |

| Read the sample log from Compute Engine | 4 successful logins, 3 failed logins and 1 malformed entry skipped |

| Investigate suspicious activity | 3 failed logins followed by a successful login at 09:10:32 UTC |

| Request a missing input file | HTTP 404 response from Cloud Storage |

## Successful execution

The application successfully retrieved the authentication logs from Google Cloud Storage and analyzed them on the Compute Engine VM.

Three failed login attempts were detected from the same IP address, followed by a successful login 17 seconds after the last failed attempt.

![Successful VM execution](vm-success.png)

## Unsuccessful execution

To test what would happen if the application requested a file that did not exist, I changed the input file to missing-test.jsonl.

Google Cloud Storage returned a 404 error because the requested file was not available in the bucket.

![Missing file test](missing-file-404.png)

## Deployment and troubleshooting
I originally planned to deploy LoginTrace on Cloud Run and created a Docker image of the application. I wasn’t able to push the image to the Artifact Registry due to connection issues. I also got a permission denied error when I tried to submit a Cloud Build request. As an alternative, I deployed Login Trace to a virtual machine in Compute Engine.

During testing, the virtual machine failed to get the authentication logs with a 403 error. To resolve this I assigned the VM’s service account the Storage Object Viewer role. The application was then successfully able to retrieve and analyze the authentication logs.

## Project background
This project is built on top of LoginTrace which was developed with the help of AI.

For the Cloud Computing project I changed the application to read logs from Google Cloud Storage and run the analysis on a virtual machine in Compute Engine. AI was used to assist with troubleshooting and code refactoring.

The deployed version analyzes the logs using static rules and does not use Gemini to run the analysis tools.

EOF
git add README.md &&

git commit -m "Update README with cloud deployment, troubleshooting and testing evidence" &&

git push
