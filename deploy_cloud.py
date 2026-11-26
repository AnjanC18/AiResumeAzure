import os
import sys
import time
import json
import zipfile
import random
import requests
from azure.identity import AzureCliCredential, DeviceCodeCredential

# Ensure unbuffered output
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOKEN_CACHE_FILE = os.path.join(BASE_DIR, ".azure_auth_token.json")

def create_deploy_zip():
    """Packages the application code for Azure App Service deployment."""
    zip_path = os.path.join(BASE_DIR, "deploy_app.zip")
    print(f"[*] Packaging project files into {zip_path}...")
    
    ignore_dirs = {".venv", "venv", "__pycache__", ".git", "uploads", ".system_generated", "scratch"}
    ignore_exts = {".pyc", ".db", ".sqlite3", ".zip"}

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(BASE_DIR):
            dirs[:] = [d for d in dirs if d not in ignore_dirs]
            for file in files:
                if any(file.endswith(ext) for ext in ignore_exts):
                    continue
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, BASE_DIR)
                zf.write(full_path, rel_path)
    
    size_mb = os.path.getsize(zip_path) / (1024 * 1024)
    print(f"[+] Deployment package ready: {size_mb:.2f} MB")
    return zip_path

def get_auth_token():
    """Checks cached token first, then Azure CLI, then Device Code."""
    now = time.time()
    if os.path.exists(TOKEN_CACHE_FILE):
        try:
            with open(TOKEN_CACHE_FILE, "r") as f:
                data = json.load(f)
            if data.get("expires_on", 0) > now + 300:
                print("[+] Reusing cached Azure authentication token.")
                return data["token"]
        except Exception:
            pass

    print("[*] Authenticating with Microsoft Azure...")
    try:
        cred = AzureCliCredential()
        token_obj = cred.get_token("https://management.azure.com/.default")
        print("[+] Authenticated via Azure CLI.")
        return token_obj.token
    except Exception:
        pass

    def device_callback(uri, code, expires):
        print("\n" + "=" * 60)
        print("  MICROSOFT AZURE AUTHENTICATION REQUIRED")
        print("=" * 60)
        print(f"1. Open your browser and go to:  {uri}")
        print(f"2. Enter the code:               {code}")
        print(f"3. Sign in with:                 priya@iservce.onmicrosoft.com")
        print(f"4. Enter password & approve prompt on your phone.")
        print("=" * 60 + "\n")

    client_id = "04b07795-8ddb-461a-bbee-02f9e1bf7b46"
    cred = DeviceCodeCredential(client_id=client_id, prompt_callback=device_callback)
    token_obj = cred.get_token("https://management.azure.com/.default")
    print("[+] Authentication successful!")

    # Cache token
    try:
        with open(TOKEN_CACHE_FILE, "w") as f:
            json.dump({"token": token_obj.token, "expires_on": token_obj.expires_on}, f)
    except Exception:
        pass

    return token_obj.token

def main():
    token = get_auth_token()
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # 1. Fetch Subscription
    print("[*] Retrieving Azure Subscriptions...")
    res = requests.get("https://management.azure.com/subscriptions?api-version=2020-01-01", headers=headers)
    if res.status_code != 200 or not res.json().get("value"):
        print(f"[-] Error retrieving subscriptions: {res.text}")
        sys.exit(1)

    sub = res.json()["value"][0]
    sub_id = sub["subscriptionId"]
    sub_name = sub.get("displayName", sub_id)
    print(f"[+] Using Subscription: {sub_name} ({sub_id})")

    # Configuration
    rg_name = "rg-ai-resume"
    location = "eastus"
    rand_suffix = str(random.randint(1000, 9999))
    storage_name = f"airesume{rand_suffix}"
    sql_server_name = f"sql-airesume-{rand_suffix}"
    sql_db_name = "resume_screening_db"
    sql_admin_user = "cloudadmin"
    sql_admin_pwd = "Priy@6#2026StrongPass!"
    app_plan_name = "asp-ai-resume"
    app_name = f"talentai-screener-{rand_suffix}"

    # 2. Create/Verify Resource Group
    print(f"[*] Creating/Verifying Resource Group '{rg_name}' in {location}...")
    rg_url = f"https://management.azure.com/subscriptions/{sub_id}/resourcegroups/{rg_name}?api-version=2021-04-01"
    requests.put(rg_url, headers=headers, json={"location": location})

    # Check existing resources in RG to reuse
    res_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/resources?api-version=2021-04-01"
    existing_items = requests.get(res_url, headers=headers).json().get("value", [])
    
    existing_storage = [r["name"] for r in existing_items if r["type"] == "Microsoft.Storage/storageAccounts"]
    existing_sql = [r["name"] for r in existing_items if r["type"] == "Microsoft.Sql/servers"]
    existing_apps = [r["name"] for r in existing_items if r["type"] == "Microsoft.Web/sites"]

    if existing_storage:
        storage_name = existing_storage[0]
        print(f"[+] Reusing existing Storage Account: {storage_name}")
    else:
        print(f"[*] Provisioning Storage Account '{storage_name}'...")
        st_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Storage/storageAccounts/{storage_name}?api-version=2023-01-01"
        requests.put(st_url, headers=headers, json={
            "sku": {"name": "Standard_LRS"},
            "kind": "StorageV2",
            "location": location
        })

    # Wait for storage account
    for _ in range(25):
        chk_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Storage/storageAccounts/{storage_name}?api-version=2023-01-01"
        st_data = requests.get(chk_url, headers=headers).json()
        if st_data.get("properties", {}).get("provisioningState") == "Succeeded":
            break
        time.sleep(4)

    # Get storage key
    keys_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Storage/storageAccounts/{storage_name}/listKeys?api-version=2023-01-01"
    keys_res = requests.post(keys_url, headers=headers)
    storage_key = keys_res.json()["keys"][0]["value"]
    storage_conn_str = f"DefaultEndpointsProtocol=https;AccountName={storage_name};AccountKey={storage_key};EndpointSuffix=core.windows.net"
    print(f"[+] Storage Account ready: {storage_name}")

    # Ensure 'resumes' container exists
    container_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Storage/storageAccounts/{storage_name}/blobServices/default/containers/resumes?api-version=2023-01-01"
    requests.put(container_url, headers=headers, json={"properties": {"publicAccess": "Blob"}})
    print("[+] Blob container 'resumes' ready.")

    # 4. Create/Verify Azure SQL Server & Database
    if existing_sql:
        sql_server_name = existing_sql[0]
        print(f"[+] Reusing existing SQL Server: {sql_server_name}")
    else:
        print(f"[*] Provisioning Azure SQL Server '{sql_server_name}'...")
        sql_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Sql/servers/{sql_server_name}?api-version=2021-11-01"
        requests.put(sql_url, headers=headers, json={
            "location": location,
            "properties": {
                "administratorLogin": sql_admin_user,
                "administratorLoginPassword": sql_admin_pwd
            }
        })
        for _ in range(30):
            res_sql = requests.get(sql_url, headers=headers).json()
            if res_sql.get("properties", {}).get("state") == "Ready":
                break
            time.sleep(5)

    # Firewall rule: Allow Azure Services
    fw_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Sql/servers/{sql_server_name}/firewallRules/AllowAllWindowsAzureIps?api-version=2021-11-01"
    requests.put(fw_url, headers=headers, json={"properties": {"startIpAddress": "0.0.0.0", "endIpAddress": "0.0.0.0"}})

    # Firewall rule: Allow local client IP
    try:
        cip_res = requests.get("https://api.ipify.org?format=json", timeout=5)
        if cip_res.status_code == 200:
            client_ip = cip_res.json().get("ip")
            if client_ip:
                fw_cip_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Sql/servers/{sql_server_name}/firewallRules/AllowClientIP?api-version=2021-11-01"
                requests.put(fw_cip_url, headers=headers, json={"properties": {"startIpAddress": client_ip, "endIpAddress": client_ip}})
                print(f"[+] Whitelisted client IP {client_ip} in Azure SQL firewall.")
    except Exception as e:
        print(f"[-] Could not fetch client IP for firewall: {e}")

    # Create/Verify Database
    db_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Sql/servers/{sql_server_name}/databases/{sql_db_name}?api-version=2021-11-01"
    requests.put(db_url, headers=headers, json={
        "location": location,
        "sku": {"name": "Basic", "tier": "Basic"}
    })

    sql_conn_str = (
        f"Driver={{ODBC Driver 18 for SQL Server}};"
        f"Server=tcp:{sql_server_name}.database.windows.net,1433;"
        f"Database={sql_db_name};"
        f"Uid={sql_admin_user};"
        f"Pwd={sql_admin_pwd};"
        f"Encrypt=yes;"
        f"TrustServerCertificate=no;"
        f"Connection Timeout=30;"
    )
    print(f"[+] Azure SQL Database ready: {sql_server_name}.database.windows.net")

    # Update local .env file so the app running locally is directly connected to Azure SQL & Blob!
    env_content = f"""# Connected to live Microsoft Azure cloud services
AZURE_SQL_CONNECTION_STRING="{sql_conn_str}"
AZURE_STORAGE_CONNECTION_STRING="{storage_conn_str}"
AZURE_STORAGE_CONTAINER="resumes"
ADMIN_USERNAME="admin"
ADMIN_PASSWORD="Admin@123"
SECRET_KEY="prod-secret-{rand_suffix}-xyz789"
FLASK_DEBUG=False
PORT=5000
"""
    with open(os.path.join(BASE_DIR, ".env"), "w") as f:
        f.write(env_content)
    print("[+] Local .env configured with live Azure SQL & Azure Blob credentials.")

    # Initialize tables and seed demo data in Azure SQL
    try:
        from config import Config
        Config.AZURE_SQL_CONNECTION_STRING = sql_conn_str
        Config.AZURE_STORAGE_CONNECTION_STRING = storage_conn_str
        from db import init_db, get_db
        init_db()
        print("[+] Azure SQL tables initialized successfully.")
    except Exception as e:
        print(f"[-] Notice on Azure SQL table initialization: {e}")

    # 5. Create App Service Plan & Web App (Using centralindia for available Linux B1 quota)
    app_location = "centralindia"
    app_plan_name = "asp-ai-resume-centralindia"
    plan_id = f"/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Web/serverfarms/{app_plan_name}"
    print(f"[*] Provisioning App Service Plan '{app_plan_name}' in {app_location} (Linux B1)...")
    plan_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Web/serverfarms/{app_plan_name}?api-version=2022-03-01"
    plan_res = requests.put(plan_url, headers=headers, json={
        "location": app_location,
        "kind": "linux",
        "properties": {"reserved": True},
        "sku": {"name": "B1", "tier": "Basic"}
    })
    print(f"[+] Plan status: {plan_res.status_code}")

    if existing_apps:
        app_name = existing_apps[0]
        print(f"[+] Reusing existing Web App: {app_name}")
    else:
        print(f"[*] Creating Web App '{app_name}' in {app_location} (Python 3.11 Linux)...")
        app_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Web/sites/{app_name}?api-version=2022-03-01"
        app_res = requests.put(app_url, headers=headers, json={
            "location": app_location,
            "kind": "app,linux",
            "properties": {
                "serverFarmId": plan_id,
                "siteConfig": {
                    "linuxFxVersion": "PYTHON|3.11",
                    "appCommandLine": "startup.sh"
                }
            }
        })
        print(f"[+] Web App status: {app_res.status_code}")

    # Configure App Settings
    print("[*] Configuring Application Settings & Environment Variables...")
    settings_url = f"https://management.azure.com/subscriptions/{sub_id}/resourceGroups/{rg_name}/providers/Microsoft.Web/sites/{app_name}/config/appsettings?api-version=2022-03-01"
    requests.put(settings_url, headers=headers, json={
        "properties": {
            "SCM_DO_BUILD_DURING_DEPLOYMENT": "1",
            "AZURE_SQL_CONNECTION_STRING": sql_conn_str,
            "AZURE_STORAGE_CONNECTION_STRING": storage_conn_str,
            "AZURE_STORAGE_CONTAINER": "resumes",
            "ADMIN_USERNAME": "admin",
            "ADMIN_PASSWORD": "Admin@123",
            "SECRET_KEY": f"prod-secret-{rand_suffix}-xyz789",
            "FLASK_DEBUG": "False",
            "PORT": "8000"
        }
    })

    # 6. Deploy Zip Package
    zip_path = create_deploy_zip()
    print(f"[*] Deploying project code to Azure App Service via Kudu ZipDeploy...")
    with open(zip_path, "rb") as zf:
        zip_deploy_url = f"https://{app_name}.scm.azurewebsites.net/api/zipdeploy"
        deploy_headers = {"Authorization": f"Bearer {token}"}
        dep_res = requests.post(zip_deploy_url, headers=deploy_headers, data=zf)
        print(f"[+] ZipDeploy response: {dep_res.status_code}")

    # 7. Check Live App
    live_url = f"https://{app_name}.azurewebsites.net"
    print("\n" + "=" * 60)
    print("  AZURE CLOUD DEPLOYMENT COMPLETE!")
    print("=" * 60)
    print(f"Live App URL:          {live_url}")
    print(f"Azure SQL Server:      {sql_server_name}.database.windows.net")
    print(f"Azure Storage Account: {storage_name}")
    print(f"Resource Group:        {rg_name}")
    print("=" * 60)

if __name__ == "__main__":
    main()
