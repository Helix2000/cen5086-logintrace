cd ~/cen5086-logintrace

cat > README.md <<'EOF'

# LoginTrace

Final Project for CEN5086, Section 001 - Cloud Computing Jose Marrero
## What it does
LoginTrace parses authentication logs and generates alerts on users attempting to log in three or more times from the same source IP in a 5 minute period. It also reports if a successful log in occurs within 5 minutes of the last failed attempt. This alerts the analyst to more closely review that activity.

## Cloud architecture

The sample logs are stored in Google Cloud Storage. A Compute Engine virtual machine runs the code. run_job.py, which calls the two log analysis tools in mcp_server.py. 
The VM’s service account is granted the Storage Object Viewer role on the input bucket.

## How to run the solution
From the project folder on a VM with uv installed and read access to the bucket, run this command with your Cloud Storage URI.
```bash

LOGINTRACE_LOG_URI="gs://YOUR-BUCKET/sample_auth.jsonl" \

uv run --locked python run_job.py

```
## Test results
| Test | Observed result |
| --- | --- |
| Read the sample log from Compute Engine | 4 successful logins, 3 failed logins and 1 malformed login skipped |
| Investigate suspicious activity | 3 failed logins followed by successful login at 09:10:32 UTC |
| Request a missing input file | 404 response from Cloud Storage for the missing object |

## Deployment and troubleshooting
I created a Docker image for Cloud Run. However, pushing to Artifact Registry timed out and Cloud Build failed to submit the build. Instead, I used Compute Engine to run the batch script on the VM.

The VM received 403 response when trying to read the login trace logs. To resolve this I added Storage Object Viewer permissions to the service account on the VM.

## Project background
This project was developed based on LoginTrace, which is covered in my Security Engineering with Generative

AI course. I utilized AI for code review and refactoring. Verified Cloud Computing is currently configured to use the rule based analysis mode.

EOF
git add README.md &&

git commit -m "Document LoginTrace deployment and test results" &&

git push
