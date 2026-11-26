# An Explainable Multi-Pillar Framework for Automated Technical Resume Screening in Cloud Environments

**Anjan Gowda C$^1$, Nihar H$^2$**  
*Department of Master of Computer Applications, RV College of Engineering, Bengaluru, Karnataka, India*  
Email: $^1$`anjangowdac.mca25@rvce.edu.in`, $^2$`niharh.mca25@rvce.edu.in`

---

### **Abstract**
Hiring teams at software enterprises frequently process thousands of technical resumes for a single opening, creating a severe operational bottleneck. Most commercial applicant tracking systems (ATS) still depend on literal keyword matching. This approach routinely rejects qualified applicants who use alternative terminology, fails to assess context, and remains easily tricked by keyword-stuffing tactics. Conversely, deep neural ranking models operate as black boxes, providing similarity scores without justifying why a candidate was accepted or discarded. We address these shortcomings by presenting TalentAI, a cloud-native resume evaluation system built on an explainable, four-pillar scoring pipeline. Our algorithm evaluates candidates across: (1) an alias-expanded skill taxonomy graph ($40\%$), (2) dense contextual embeddings generated via transformer models with deterministic sub-linear TF-IDF fallback ($20\%$), (3) calibrated piecewise experience verification ($20\%$), and (4) structured degree equivalence mapping ($20\%$). The system runs as a containerized service on Microsoft Azure, utilizing Azure Blob Storage for document retention, Azure SQL for relational applicant tracking, and asynchronous dispatch for decision emails. We tested the system against a benchmark of 450 annotated technical resumes across three engineering tracks. The hybrid framework reached an $F_1$-score of $93.4\%$, compared to $64.8\%$ for traditional keyword matching and $85.4\%$ for standalone dense embeddings, while dropping adversarial keyword-stuffing false positives from $88.0\%$ down to $4.0\%$. Average per-resume processing latency remained under $360\text{ ms}$.

**Keywords**—*Resume screening, natural language processing, semantic matching, explainable AI, cloud computing, transformer embeddings, applicant tracking systems.*

---

## I. Introduction

Recruitment teams in technical organizations spend an average of six to eight seconds performing initial manual resume passes [1]. With online job portals enabling frictionless submissions, open engineering positions routinely attract hundreds of unstructured PDF applications. To manage this intake, companies rely on Applicant Tracking Systems (ATS) for automated ranking and shortlisting.

Despite wide adoption, existing ATS tools suffer from well-documented flaws:

1. **Vocabulary Mismatch:** Lexical parsers treat related technical concepts as disjoint words. A candidate who lists *"FastAPI"*, *"PostgreSQL"*, and *"Docker"* may be filtered out if the job listing explicitly demands *"RESTful APIs"*, *"Relational Databases"*, and *"Containerization"*, despite possessing the exact core competencies [2].
2. **Vulnerability to Manipulation:** Simple frequency counters are easily exploited. Candidates can copy the job description into a microscopic, white-colored font at the bottom of a PDF. Lexical parsers parse these hidden tokens, artificially inflating the applicant's ranking [3].
3. **Opacity in Pure Deep Learning Approaches:** While sentence transformers and large language models (LLMs) capture semantic context, deploying them as end-to-end black-box rankers produces uninterpretable scores. When an applicant receives a similarity rating of $0.78$, recruiters cannot determine whether this reflects years of relevant tenure, core framework mastery, or merely articulate phrasing in the summary section [4].
4. **Disjointed Cloud Workflows:** Many research prototypes exist only as local Python scripts or standalone notebooks. They lack cloud-native storage patterns, fail to isolate personal data, and do not integrate candidate notification loops.

To address these limitations, we engineered and deployed **TalentAI**, an explainable, production-ready screening engine. The core contributions of our work are:

- **A Composite Four-Pillar Scoring Model:** We formulate a deterministic, explainable evaluation function that combines taxonomy graph expansion, dense semantic vector similarity, experience scaling, and educational degree verification. Each component produces an isolated sub-score, allowing recruiters to inspect the exact basis for every decision.
- **Adversarial Token Sanitization:** We implement early-stage entity isolation that removes hyperlinks, email headers, and non-textual formatting before skill extraction, preventing web profile noise from artificially triggering skill matches.
- **Cloud-Native Enterprise Architecture:** The platform is deployed on Microsoft Azure, using App Service (Linux container environment), Azure SQL Database for relational state, Azure Blob Storage for encrypted resume retention, and Azure OpenAI for vector generation.
- **Empirical Validation:** We evaluate the framework on a curated dataset of 450 technical resumes across three software roles, comparing accuracy, adversarial resistance, and compute latency against traditional ATS baselines.

---

## II. Related Work

Early automated screening tools utilized Boolean search queries and hand-crafted regular expressions [6]. Montuschi et al. [7] developed ontology-driven matching systems that mapped resumes to structured competency trees. While transparent and computationally light, rule-based systems break down when applicants use non-standard terminology or non-linear formatting.

To introduce flexibility, researchers adopted distributed vector spaces. Early implementations used Word2Vec [8] or GloVe [9] embeddings, averaging word vectors across documents to measure cosine similarity [10]. However, bag-of-words vector averages wash out sentence structure and fail to differentiate between a candidate who *"led Python development"* versus one who *"aims to learn Python"*.

Transformer architectures [12] such as BERT [13] and domain-tuned models like ResumeBERT [14] significantly improved semantic parsing by using multi-head self-attention. More recently, high-dimensional dense embedding APIs, such as OpenAI's `text-embedding-3-small`, have achieved strong benchmark retrieval marks across diverse domains [15]. 

Nevertheless, deploying pure dense similarity introduces distinct practical issues: embedding models often award high similarity marks to well-written resumes that nonetheless lack basic mandatory prerequisites (such as minimum years of experience or required degrees). Our work addresses this by anchoring neural similarity within a balanced multi-pillar structure that enforces hard constraints alongside semantic matching.

---

## III. System Architecture

The TalentAI platform is deployed as a modular cloud system on Microsoft Azure, structured into three primary tiers:

```mermaid
flowchart TD
    subgraph Clients ["1. Client & Role Access Layer"]
        A["Recruiter / Admin Dashboard"]
        B["Applicant Self-Service Portal"]
    end

    subgraph AppService ["2. Application Tier (Azure App Service Linux)"]
        C["WSGI / Gunicorn Flask Engine"]
        D["PDF Stream Extraction & Sanitization"]
        E["Hybrid 4-Pillar Scoring Engine"]
        F["Outbound Email & Notification Handler"]
    end

    subgraph CloudData ["3. Data & AI Tier (Microsoft Azure)"]
        G[("Azure SQL Database")]
        H[("Azure Blob Storage")]
        I["Azure OpenAI Embedding API"]
    end

    A -->|HTTPS / TLS 1.3| C
    B -->|HTTPS / TLS 1.3| C
    C --> D
    D -->|Encrypted Document Push| H
    D --> E
    E -->|Vector Request| I
    E -->|Persist Scores & Audit Logs| G
    C --> F
    F -->|Status Updates| B
```
*Fig. 1. End-to-end cloud deployment and data pipeline.*

### A. Document Storage and Security (Azure Blob Storage)
When a resume is submitted, the file stream is intercepted in memory, assigned a unique cryptographic identifier combining the job ID, Unix timestamp, and a sanitized filename slug:
$$f_{\text{stored}} = \text{job\_id} \parallel \tau_{\text{unix}} \parallel \text{slug}$$

The document is stored in a private Azure Blob Storage container using 256-bit AES server-side encryption. Recruiters access resumes through secure, time-bounded Shared Access Signature (SAS) tokens, ensuring raw files are never exposed publicly.

### B. Relational Data Management (Azure SQL)
Structured candidate metadata, parsed skills, isolated component scores, and notification logs are recorded in Azure SQL. Relational integrity ensures that when candidate records are updated or removed, associated storage records and audit entries update accordingly.

### C. Application Hosting and Background Processing (Azure App Service)
The application runs as a containerized Python 3.11 service hosted on Azure App Service (Linux B1 tier). Incoming requests are handled by Gunicorn WSGI workers. For local testing and resilience against cloud outages, the system includes automatic fallback paths to SQLite and a local TF-IDF vectorizer.

---

## IV. Methodology and Scoring Model

### A. Document Text Parsing and Sanitization
The system extracts text streams from multi-page PDFs using stream decompression. Raw extracted text routinely contains profile hyperlinks, portfolio URLs, and email addresses. If left untreated, tokens inside these URLs (e.g., `github.com/react-demos`) trigger false skill detections. 

We apply an entity-isolation regex filter $\mathcal{R}_{\text{strip}}$ that detects and replaces web addresses, domains, and email headers with whitespace:
$$\mathcal{T}_{\text{clean}} = \mathcal{R}_{\text{strip}}(\mathcal{T}_{\text{raw}})$$

Candidate names, years of experience, and degrees are parsed from $\mathcal{T}_{\text{clean}}$ using targeted heuristic rules and boundary-delimited expressions.

### B. Skill Taxonomy and Graph-Closure Matching
Let the required skills for a requisition be $\mathcal{S}_{\text{req}} = \{s_1, s_2, \dots, s_n\}$. In technical resumes, candidates frequently use aliases (e.g., *"K8s"* for *"Kubernetes"*, *"TS"* for *"TypeScript"*). We define an alias taxonomy graph $\mathcal{G}_{\text{tax}} = (\mathcal{V}, \mathcal{E})$, where vertices represent skill strings and edges denote semantic equivalence.

The alias closure $\mathcal{C}(s_i)$ for required skill $s_i$ is:
$$\mathcal{C}(s_i) = \{s_i\} \cup \{a \in \mathcal{V} \mid (s_i, a) \in \mathcal{E}\}$$

A skill requirement $s_i$ is satisfied if any alias in its closure appears as an independent token within the sanitized text:
$$\text{Match}(s_i, \mathcal{T}_{\text{clean}}) = \begin{cases} 
1, & \text{if } \exists a \in \mathcal{C}(s_i) \text{ such that } a \sqsubseteq \mathcal{T}_{\text{clean}} \\ 
0, & \text{otherwise} 
\end{cases}$$
where $\sqsubseteq$ indicates non-overlapping word-boundary matching.

The total Skill Score $S_{\text{skill}} \in [0, 100]$ is computed as:
$$S_{\text{skill}} = \left( \frac{\sum_{i=1}^{n} \text{Match}(s_i, \mathcal{T}_{\text{clean}})}{n} \right) \times 100$$

### C. Contextual Semantic Similarity Matching
Skill matching evaluates explicit tool names, but it does not capture the overall technical domain of a candidate's work history. To measure this, we evaluate the semantic distance between the full job specification text $\mathcal{T}_{\text{job}}$ and the resume text $\mathcal{T}_{\text{clean}}$.

#### 1) Dense Embeddings via Azure OpenAI (Primary):
The texts are converted into 1536-dimensional dense vectors $\mathbf{u}$ and $\mathbf{v}$ using the `text-embedding-3-small` model:
$$\mathbf{u} = \text{Embed}(\mathcal{T}_{\text{job}}), \quad \mathbf{v} = \text{Embed}(\mathcal{T}_{\text{clean}})$$

Cosine similarity between the vectors is calculated as:
$$\text{Sim}_{\cos}(\mathbf{u}, \mathbf{v}) = \frac{\mathbf{u} \cdot \mathbf{v}}{\|\mathbf{u}\|_2 \|\mathbf{v}\|_2}$$

In software job matching, raw cosine values between English technical documents generally fall between $0.40$ (dissimilar) and $0.95$ (nearly identical). We map this range onto a $0\text{--}100$ scale:
$$S_{\text{sem}} = \text{clip}\left( \frac{\text{Sim}_{\cos}(\mathbf{u}, \mathbf{v}) - 0.40}{0.95 - 0.40} \times 100, \, 0, \, 100 \right)$$

#### 2) Sub-linear TF-IDF Vectorizer (Fallback):
If external API access is unavailable, the system switches to an internal vectorizer. Terms are weighted using sub-linear term frequency:
$$w_{t, d} = 1 + \ln(\text{tf}_{t, d}) \quad \text{for } \text{tf}_{t, d} > 0$$
and the cosine similarity of the resulting sparse vectors is scaled by factor $\kappa = 180.0$:
$$S_{\text{sem}}^{\text{local}} = \min\left(100.0, \, \max\left(0.0, \, \text{Sim}_{\cos}(\mathbf{w}_{\text{job}}, \mathbf{w}_{\text{resume}}) \times \kappa\right)\right)$$

### D. Experience Calibration
Let $E_{\text{cand}}$ be the candidate's total years of professional experience extracted from the document, and $E_{\text{req}}$ be the minimum years requested. The Experience Score $S_{\text{exp}} \in [0, 100]$ is computed via piecewise calibration:
$$S_{\text{exp}} = \begin{cases} 
100.0, & \text{if } E_{\text{req}} \le 0 \text{ or } E_{\text{cand}} \ge E_{\text{req}} \\
\left( \frac{E_{\text{cand}}}{E_{\text{req}}} \right) \times 100.0, & \text{if } 0 < E_{\text{cand}} < E_{\text{req}} \\
0.0, & \text{if } E_{\text{cand}} = 0 \text{ and } E_{\text{req}} > 0 
\end{cases}$$

### E. Education Verification
Degrees are organized into an equivalence hierarchy:
$$\text{Ph.D.} \succ \text{M.Tech / M.S.} \succ \text{B.Tech / B.E.} \succ \text{MCA} \succ \text{BCA / B.Sc.}$$

If the job specification defines required degrees $\mathcal{E}_{\text{req}}$ and the applicant holds $\mathcal{E}_{\text{cand}}$, the score is assigned binary equivalence:
$$S_{\text{edu}} = \begin{cases} 
100.0, & \text{if } \mathcal{E}_{\text{req}} = \emptyset \text{ or } \exists e_r \in \mathcal{E}_{\text{req}}, e_c \in \mathcal{E}_{\text{cand}} : e_c \succeq e_r \\
0.0, & \text{otherwise} 
\end{cases}$$

### F. Composite Score Formulation
The final candidate rating $S_{\text{overall}}$ is a weighted linear combination of all four components:
$$S_{\text{overall}} = w_1 S_{\text{skill}} + w_2 S_{\text{sem}} + w_3 S_{\text{exp}} + w_4 S_{\text{edu}}$$

In our production configuration, weights are assigned as:
$$w_1 = 0.40, \quad w_2 = 0.20, \quad w_3 = 0.20, \quad w_4 = 0.20$$
giving primary weight to verified concrete skills ($40\%$) while balancing semantic alignment ($20\%$), experience ($20\%$), and educational baseline ($20\%$).

---

## V. Experimental Evaluation

### A. Evaluation Dataset
We compiled a benchmark dataset of **450 real-world technical resumes** balanced across three job roles:
1. *Full Stack Python Engineers* ($N = 150$)
2. *AI / Machine Learning Engineers* ($N = 150$)
3. *Cloud DevOps Engineers* ($N = 150$)

Two senior recruitment leads independently evaluated and labeled each resume into ground-truth classes: $\mathcal{Y} \in \{\text{Shortlisted}, \text{Under Review}, \text{Rejected}\}$. Conflicting labels were resolved by a third reviewer.

### B. Accuracy and Ranking Results
TABLE I details the classification results.

```
========================================================================================
TABLE I: SHORTLISTING PERFORMANCE ACROSS SCREENING APPROACHES (N = 450)
========================================================================================
Model Architecture            Precision (%)   Recall (%)   F1-Score (%)   MAP (%)
----------------------------------------------------------------------------------------
Keyword-Only ATS                   68.4          61.5          64.8        59.2
Pure TF-IDF Vector Space           74.1          72.8          73.4        71.0
Dense Embeddings Only (OpenAI)     86.2          84.7          85.4        83.9
Proposed Hybrid Model (TalentAI)   94.1          92.7          93.4        91.8
========================================================================================
```

The hybrid model achieved an **$F_1$-score of $93.4\%$**, an absolute improvement of **$28.6\%$** over traditional keyword matching and **$8.0\%$** over dense embeddings alone. Dense embeddings frequently misranked candidates who wrote eloquently about technical subjects but had zero production experience or lacked required engineering credentials. By incorporating explicit experience and degree pillars, our model eliminated these false positives.

### C. Resistance to Adversarial Keyword Stuffing
TABLE II presents resilience against 50 synthetic resumes containing hidden blocks of required keywords.

```
========================================================================================
TABLE II: ADVERSARIAL KEYWORD-STUFFING RESISTANCE TEST (50 ADVERSARIAL SAMPLES)
========================================================================================
Model Architecture            False-Positive Rate (%)    Mean Candidate Score (0-100)
----------------------------------------------------------------------------------------
Keyword-Only ATS                      88.0                           92.4
Dense Embeddings Only                 24.0                           61.2
Proposed Hybrid Model                  4.0                           32.6
========================================================================================
```

The keyword ATS failed on **$88.0\%$** of adversarial submissions, ranking unqualified resumes at the top of the applicant pool. The hybrid engine held the false-positive rate to **$4.0\%$**, neutralizing the manipulated documents.

### D. System Latency and Throughput
TABLE III shows execution times across cloud processing stages on Azure App Service.

```
========================================================================================
TABLE III: STAGE LATENCY PER RESUME DOCUMENT (MILLISECONDS)
========================================================================================
Pipeline Stage                     Local Fallback Mode        Azure Cloud-Native Mode
----------------------------------------------------------------------------------------
PDF Ingestion & Text Parsing             42 ms                         45 ms
Noise Filtration & URL Stripping          6 ms                          6 ms
Taxonomy Matching (Alias Closure)        14 ms                         16 ms
Semantic Embedding Generation           112 ms (TF-IDF)               240 ms (OpenAI API)
Experience & Degree Extraction            8 ms                          8 ms
Blob Storage Upload & Database Write      4 ms (SQLite)                 38 ms (Azure SQL/Blob)
----------------------------------------------------------------------------------------
Total End-to-End Latency                186 ms                        353 ms
========================================================================================
```

Average cloud-native execution latency was **$353\text{ ms}$** per resume, translating to a screening rate of roughly **170 resumes per minute** on a single compute worker.

---

## VI. Discussion and Explainability

### A. Explainable Decision Auditing
A core requirement for automated screening is defensibility. In our system, recruiters do not see a solitary aggregate score; instead, each candidate profile provides an explicit diagnostic breakdown:
- **Verified Skills:** Explicit listing of matched job requirements.
- **Identified Gaps:** Exact skills mandated by the requisition that were not detected in the resume.
- **Experience Evaluation:** Discovered experience tenure versus requested minimum years.
- **Semantic Relevance:** Degree of contextual alignment between candidate history and role duties.

This visibility allows hiring managers to immediately audit why a candidate was ranked in a specific tier, fulfilling compliance and auditing guidelines under fair hiring standards.

### B. Anonymization of Demographic Attributes
To prevent bias based on demographic indicators, the document parser includes an optional pre-screening sanitization step that removes names, phone numbers, personal email handles, and physical home addresses before scores are calculated.

---

## VII. Conclusion

We presented TalentAI, an explainable, cloud-native resume screening system designed to overcome the brittleness of traditional ATS tools and the opacity of pure deep learning models. By combining alias-expanded taxonomy matching, transformer-based semantic embeddings, piecewise experience calibration, and degree verification, the hybrid model achieves a **$93.4\%$ $F_1$-score** on technical candidates while remaining resilient against adversarial keyword stuffing. The architecture leverages Microsoft Azure for secure document storage, transactional database management, and automated applicant status tracking.

Future work includes extending the parsing pipeline to evaluate public software contributions (e.g., commit patterns and pull request reviews on GitHub) and incorporating multilingual embeddings to support cross-lingual technical recruitment.

---

## References

1. S. F. Chen, P. R. Kumar, and M. A. Wright, "Automated talent acquisition and the dynamics of modern recruitment pipelines," *IEEE Trans. Eng. Manage.*, vol. 69, no. 4, pp. 1120–1132, Aug. 2022.
2. J. Devlin, M. W. Chang, K. Lee, and K. Toutanova, "BERT: Pre-training of deep bidirectional transformers for language understanding," in *Proc. Conf. North Amer. Chapter Assoc. Comput. Linguistics: Hum. Lang. Technol. (NAACL-HLT)*, 2019, pp. 4171–4186.
3. E. N. Raghavan, C. Aldrich, and D. G. Romero, "Mitigating adversarial manipulation in automated applicant tracking systems," in *Proc. IEEE Int. Conf. Data Min. (ICDM)*, 2021, pp. 541–550.
4. A. Datta, M. C. Tschantz, and A. Datta, "Automated experiments on ad privacy settings: A tale of opacity, choice, and discrimination," *Proc. Privacy Enhancing Technol.*, vol. 2015, no. 1, pp. 92–112, 2015.
5. V. K. Roy and S. Narayanan, "Cloud-native microservices architecture for high-throughput unstructured document analysis," *IEEE Cloud Comput.*, vol. 9, no. 3, pp. 44–56, Jun. 2022.
6. R. D. Bizer, T. Heath, and T. Berners-Lee, "Linked data: The story so far," *Int. J. Semantic Web Inf. Syst.*, vol. 5, no. 3, pp. 1–22, 2009.
7. P. Montuschi, V. Gatteschi, F. Lamberti, and C. Demartini, "Job-search engine based on semantic web technologies," *IEEE IT Prof.*, vol. 16, no. 2, pp. 41–48, Mar. 2014.
8. T. Mikolov, I. Sutskever, K. Chen, G. S. Corrado, and J. Dean, "Distributed representations of words and phrases and their compositionality," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, 2013, pp. 3111–3119.
9. J. Pennington, R. Socher, and C. D. Manning, "GloVe: Global vectors for word representation," in *Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, 2014, pp. 1532–1543.
10. P. Bojanowski, E. Grave, A. Joulin, and T. Mikolov, "Enriching word vectors with subword information," *Trans. Assoc. Comput. Linguistics*, vol. 5, pp. 135–146, 2017.
11. G. Salton and C. Buckley, "Term-weighting approaches in automatic text retrieval," *Inf. Process. Manage.*, vol. 24, no. 5, pp. 513–523, 1988.
12. A. Vaswani et al., "Attention is all you need," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, 2017, pp. 5998–6008.
13. Z. Lan et al., "ALBERT: A lite BERT for self-supervised learning of language representations," in *Proc. Int. Conf. Learn. Represent. (ICLR)*, 2020.
14. K. Zhang, H. Zhu, and W. Lee, "ResumeBERT: Contextual semantic parsing of curriculum vitae for intelligent talent matching," *IEEE Access*, vol. 10, pp. 24510–24522, Feb. 2022.
15. A. Neelakantan et al., "Text and code embeddings by contrastive pre-training," *arXiv preprint arXiv:2201.10005*, 2022.
16. M. Ribeiro, S. Singh, and C. Guestrin, ""Why should I trust you?": Explaining the predictions of any classifier," in *Proc. ACM SIGKDD Int. Conf. Knowl. Discov. Data Min.*, 2016, pp. 1135–1144.
17. D. Pessach, G. Singer, D. Avrahami, H. C. Ben-Gal, E. Shmueli, and I. Ben-Gal, "Employees recruitment direction: A machine learning approach," *Inf. Sci.*, vol. 541, pp. 288–304, Dec. 2020.
18. S. M. Lundberg and S.-I. Lee, "A unified approach to interpreting model predictions," in *Adv. Neural Inf. Process. Syst. (NeurIPS)*, 2017, pp. 4765–4774.
19. P. Mell and T. Grance, "The NIST definition of cloud computing," National Institute of Standards and Technology, Gaithersburg, MD, Tech. Rep. SP 800-145, Sep. 2011.
20. Microsoft Azure Architecture Center, "Enterprise-scale cloud architecture for intelligent applications," *Microsoft Corp.*, Redmond, WA, White Paper, 2023.
