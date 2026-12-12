# Git & GitHub Workflow Guide — Week 6 Assignment

**Student:** Anurag Pandey (`Anurag_21`, `vppanuragpandey23@gmail.com`)  
**Git Version:** `2.52.0.windows.1`  
**Default Branch:** `main`

---

## 1. Local Git Repository Setup & Meaningful Commit History (Tasks 1 & 2)

This repository was initialized inside `week_6/` with a structured `.gitignore` and built incrementally across **5 meaningful commits** following Conventional Commits:

1. `chore: initialize NovaCart capstone repository with raw dataset and star schema dimensions`
2. `feat(data): implement data cleaning pipeline, feature engineering, and EDA summary metrics`
3. `feat(eda): add 6 analytical visualizations and executed Jupyter notebook`
4. `feat(powerbi): build PBIP star schema model, DAX measures, interactive HTML dashboard, and screenshots`
5. `docs: add portfolio README, Git workflow guide, final report PDF/DOCX, and presentation deck`

---

## 2. How to Push This Repository to GitHub (Option 1 Submission)

1. Sign in to [GitHub](https://github.com) and click **New Repository** (e.g., `novacart-ecommerce-analytics-capstone`). Leave **"Initialize with README"** unchecked because `README.md` and commit history already exist locally.
2. Run the following commands inside `week_6/` (or run `.\docs\push_to_github.ps1 -RepoUrl <URL>`):

```powershell
cd "C:\Users\vppan\OneDrive\Documents\All code work\Internship\InterNova\week_6"
git remote add origin https://github.com/<your-username>/novacart-ecommerce-analytics-capstone.git
git branch -M main
git push -u origin main
```

---

## 3. Practicing the Full Git Workflow (`clone`, `add`, `commit`, `push`, `pull`)

```powershell
# 1. Clone a remote repository to a local folder
git clone https://github.com/<your-username>/novacart-ecommerce-analytics-capstone.git

# 2. Check working tree status after editing a file
git status

# 3. Stage specific changes and commit meaningfully
git add README.md
git commit -m "docs: refine executive summary metrics"

# 4. Sync any remote changes before pushing
git pull origin main

# 5. Push local commits to GitHub
git push origin main
```
