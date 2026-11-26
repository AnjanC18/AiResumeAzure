# Azure Cloud Architecture & Resume Storage Proof

This document provides an in-depth breakdown of how the **AI Resume Screening MVP** operates on Microsoft Azure, how each service collaborates, and concrete proof of where uploaded resumes are stored in the cloud.

---

## 1. System Architecture & Service Interaction

```mermaid
flowchart TD
    User(["Recruiter / HR User"]) -->|1. Uploads Resumes PDF| App["Azure App Service / Flask Web App"]
    
    subgraph Azure_Cloud["Microsoft Azure (Subscription: airowire-rvce)"]
        subgraph Storage["Azure Blob Storage: airesume7922"]
            Container[("Blob Container: resumes<br/>21 Resumes Stored")]
        end

        subgraph Processing["AI & NLP Processing Engine"]
            Parser["Document Parser (PyPDF2)"]
            NLP["Skill & Metadata Extraction"]
            AI["Semantic Embedding Matcher (4-Pillar Score)"]
        end

        subgraph Database["Azure SQL Database: sql-airesume-7922"]
            SQL[("Database: resume_screening_db<br/>Tables: jobs, candidates")]
        end
    end

    App -->|2. Stream PDF binary| Container
    Container -.->|Returns permanent Blob URL| App
    App -->|3. Extract Text & Clean URLs| Parser
    Parser -->|4. Regex & Entity Filter| NLP
    NLP -->|5. Compute Match %| AI
    AI -->|6. Store Candidate & Blob URL| SQL
    SQL -->|7. Query Ranked Results| App
    App -->|8. Render Dashboard with Skill Highlights| User
```

---

## 2. Step-by-Step Document Lifecycle

### Step 1: Upload & Ingestion
- The recruiter opens a Job requisition and uploads one or multiple candidate resumes (`.pdf`).
- The Flask backend (`app.py` &rarr; `upload_resumes` route) sanitizes the filenames with a timestamp and job ID prefix (e.g. `6_1794629722_Amithm_RVCE25MCA079.pdf`) to prevent naming collisions.

### Step 2: Cloud Storage in Azure Blob Storage
- `storage.py` takes the file stream and calls the Azure Storage SDK:
  ```python
  blob_client = container_client.get_blob_client(filename)
  blob_client.upload_blob(file_data, overwrite=True, content_settings=ContentSettings(content_type="application/pdf"))
  blob_url = blob_client.url
  ```
- The resume is safely uploaded into the container `resumes` inside the storage account `airesume7922`.
- Azure returns an immutable HTTPS Blob URL:
  `https://airesume7922.blob.core.windows.net/resumes/<filename>.pdf`

### Step 3: Text & Skill Extraction
- `resume_parser.py` extracts raw text from the PDF.
- Contact info (Email, Phone) and Candidate Name are extracted.
- Before skill matching, **URLs and email domains are stripped** (preventing false positives like `github.com` matching the skill `Git`).
- Extracted skills are matched against the predefined taxonomy and the job's required skills.

### Step 4: 4-Pillar AI Matching Engine
- `ai_matcher.py` calculates a composite score out of 100%:
  1. **Skills Match (40%):** Overlap between candidate skills and required job skills.
  2. **Semantic AI Similarity (20%):** Cosine similarity between job description embeddings and candidate resume embeddings.
  3. **Experience Match (20%):** Candidate years of experience evaluated against minimum requirements.
  4. **Education Match (20%):** Degree qualifications (B.Tech, MCA, M.S., Ph.D.) matched against requirements.

### Step 5: Relational Persistence in Azure SQL
- `db.py` inserts the parsed candidate, scores, status, and the **`resume_blob_url`** into the Azure SQL Database table `candidates`:
  ```sql
  INSERT INTO candidates (
      job_id, name, email, phone, resume_filename, resume_blob_url,
      extracted_text, skills, experience, overall_score, status
  ) OUTPUT INSERTED.id VALUES (...)
  ```

### Step 6: Recruiter Dashboard & Skill Highlighting
- The candidate appears in the job leaderboard ranked by score.
- When viewing a candidate profile, raw resume text displays **skills dynamically highlighted in green**.
- A direct **"View Resume (Azure Blob)"** button links straight to the document in Azure Blob Storage.

---

## 3. Where Uploaded Resumes Are Stored (Concrete Proof)

All uploaded resumes are permanently hosted in the following Azure cloud resource:

| Parameter | Azure Resource Value |
| :--- | :--- |
| **Azure Subscription** | `airowire-rvce` (`d6e4b3f9-95f1-4234-9b66-046747c96c0d`) |
| **Resource Group** | `rg-ai-resume` |
| **Storage Account Name** | `airesume7922` |
| **Primary Blob Service Endpoint** | `https://airesume7922.blob.core.windows.net/` |
| **Container Name** | `resumes` |
| **Access Level** | Blob (anonymous read access for blobs) |
| **Current Live Resumes Count** | **21 Resumes Stored** |

### Live Resumes Currently in the Azure Storage Container

| Candidate Name | File Stored in Blob Storage | Size | Direct Azure Blob Storage URL |
| :--- | :--- | :--- | :--- |
| **Priya Sharma** | `2_1794629451_Priya_Sharma_AI_Engineer.pdf` | 1.1 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/2_1794629451_Priya_Sharma_AI_Engineer.pdf) |
| **Amith M** | `6_1794629722_Amithm_RVCE25MCA079.pdf` | 86.0 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629722_Amithm_RVCE25MCA079.pdf) |
| **Anjan Gowda C** | `6_1794629724_Anjan-Gowda-C_1RV25MC014.pdf` | 219.1 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629724_Anjan-Gowda-C_1RV25MC014.pdf) |
| **Achintya K** | `6_1794629717_Achintya_RVCE25MCA026.pdf` | 171.5 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629717_Achintya_RVCE25MCA026.pdf) |
| **Aditi P Patil** | `6_1794629719_Aditi_P_RVCE25MCA068.pdf` | 3.2 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629719_Aditi_P_RVCE25MCA068.pdf) |
| **Aditi Srivathsa** | `6_1794629720_Aditi_RVCE25MCA007.pdf` | 339.8 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629720_Aditi_RVCE25MCA007.pdf) |
| **Ashwin Aithal G** | `6_1794629726_AshwinAithalG_RVCE25MC091.pdf` | 124.3 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629726_AshwinAithalG_RVCE25MC091.pdf) |
| **Bhavana B** | `6_1794629728_Bhavana_B_1RV25MC021.pdf` | 94.3 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629728_Bhavana_B_1RV25MC021.pdf) |
| **Girish Gowda H R** | `6_1794629730_Girish_RVCE25MCA032.pdf` | 309.0 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629730_Girish_RVCE25MCA032.pdf) |
| **Gopal Krishna JS** | `6_1794629732_Gopalkrishna-JS-RVCE25MCA064-.pdf` | 111.8 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629732_Gopalkrishna-JS-RVCE25MCA064-.pdf) |
| **Habeebulla Y** | `6_1794629734_Habeebulla_Y_1RV25MC036.pdf` | 125.4 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629734_Habeebulla_Y_1RV25MC036.pdf) |
| **Harikesh E L** | `6_1794629737_HarikeshEL_RVCE25MCA044.pdf` | 86.8 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629737_HarikeshEL_RVCE25MCA044.pdf) |
| **Harshal Gupta** | `6_1794629740_HarshalGuptaRVCE25MCA095.pdf` | 47.4 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629740_HarshalGuptaRVCE25MCA095.pdf) |
| **Harshini Gunturi** | `6_1794629742_Harshini_RVCE25MCA081.pdf` | 239.8 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629742_Harshini_RVCE25MCA081.pdf) |
| **Hemanth S** | `6_1794629746_Hemanth_IRV25MC040.pdf` | 71.6 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629746_Hemanth_IRV25MC040.pdf) |
| **Jairam Hegde** | `6_1794629748_Jairam_Hegde_1RV25MC041.pdf` | 642.5 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629748_Jairam_Hegde_1RV25MC041.pdf) |
| **Jatin Bansal** | `6_1794629754_JaitnRVCE25MCA097.pdf` | 49.5 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629754_JaitnRVCE25MCA097.pdf) |
| **Lohith Raj** | `6_1794629755_Lohith_RVCE25MCA023.pdf` | 382.9 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629755_Lohith_RVCE25MCA023.pdf) |
| **Supriya Jajala** | `6_1794629759_Supriya_Jajala_RVCE25MCA084_.pdf` | 316.2 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629759_Supriya_Jajala_RVCE25MCA084_.pdf) |
| **Yaswanth Gudivada** | `6_1794629762_Yaswanth_Gudivada_RVCE25MCA062.pdf` | 88.6 KB | [View Blob](https://airesume7922.blob.core.windows.net/resumes/6_1794629762_Yaswanth_Gudivada_RVCE25MCA062.pdf) |

---

## 4. How to Show / Verify Resumes in Azure (3 Methods)

### Method 1: In the Azure Portal (`portal.azure.com`)
To show anyone where the files physically live in Microsoft Azure:
1. Open your browser and navigate to **[portal.azure.com](https://portal.azure.com)**.
2. Sign in with the Azure account: `priya@iservce.onmicrosoft.com`.
3. In the top search bar, type **`airesume7922`** and select the Storage account.
4. On the left navigation sidebar under **Data storage**, click on **Containers**.
5. Click on the container named **`resumes`**.
6. **Result:** You will see the complete list of 21 uploaded PDF resumes. Clicking any PDF displays its properties, size, upload timestamp, and lets you download or preview the file.

---

### Method 2: In the Live Web Application UI
You can demonstrate the cloud connection live directly from the screening application:
1. Open the web app (either the Azure cloud instance `https://airesume-screener-7233.azurewebsites.net` or local `http://127.0.0.1:5000`).
2. Notice the green top banner:
   > 🟢 **Azure Cloud Connected:** Database: Azure SQL (`resume_screening_db`) | Storage: Azure Blob (`airesume7922/resumes`)
3. Click on **Jobs** &rarr; Select **AI Engineer (Job #2)** or **Software Engineer (Job #6)**.
4. Click on any candidate (e.g. **Priya Sharma** or **Amith**).
5. At the top of the candidate details card, look for the button labeled:
   > 📄 **View Resume (Azure Blob)**
6. When clicked, it opens the PDF directly from the Azure Blob Storage CDN URL (`https://airesume7922.blob.core.windows.net/resumes/...`).

---

### Method 3: In the Azure SQL Database (`candidates` table)
Every candidate's metadata row in the database explicitly references its Azure Storage location:
- **Server:** `sql-airesume-7922.database.windows.net`
- **Database:** `resume_screening_db`
- **Query:**
  ```sql
  SELECT id, name, resume_filename, resume_blob_url, overall_score, status 
  FROM candidates;
  ```
- **Example Record in Database:**
  - `id`: `11`
  - `name`: `Amith`
  - `resume_filename`: `6_1794629722_Amithm_RVCE25MCA079.pdf`
  - `resume_blob_url`: `https://airesume7922.blob.core.windows.net/resumes/6_1794629722_Amithm_RVCE25MCA079.pdf`
  - `overall_score`: `22.8%`

