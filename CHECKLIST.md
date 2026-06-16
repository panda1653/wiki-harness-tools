# Final Assignment Checklist

## 1. Local Verification

```powershell
cd C:\Users\panda\시스템분석\llm_wiki\final_wiki_harness
python .\scripts\smoke_test.py
python .\tools\viewer\server.py
```

Open:

```text
http://127.0.0.1:8765
```

## 2. GitHub Repository

Create a public GitHub repository with a neutral name such as:

```text
llm-wiki-harness
```

Avoid searchable course or school keywords.

## 3. Push

```powershell
git init
git add .
git commit -m "Initial LLM wiki harness"
git branch -M main
git remote add origin https://github.com/<your-id>/<repo-name>.git
git push -u origin main
```

## 4. Confirm Public

Open the GitHub repository page and confirm it is public.

## 5. Submit

Submit this text:

```text
<student id>
<name>
<github repository URL>
<public: yes>
```

