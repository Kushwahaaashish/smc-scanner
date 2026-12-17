# SMC daily scanner: setup (ek baar, ~10 minute)

1. GitHub pe nayi **public** repository banao.
2. `index.html`, `scan.py`, `symbols.txt` upload karo (Add file > Upload files).
3. Add file > Create new file, naam likho `.github/workflows/scan.yml`, aur scan.yml ka content paste karo.
4. Settings > Pages > Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
5. Actions tab > daily-scan > Run workflow (pehli baar).
6. 2-3 minute baad site: `https://<username>.github.io/<repo>/`

Iske baad Mon-Fri shaam ko apne aap chalega (GitHub kabhi der se chalata hai).

Stocks badalne ke liye `symbols.txt` edit karo. Nifty 500 chahiye to NSE ki
`ind_nifty500list.csv` repo mein daal do.

Agar workflow push pe fail ho: Settings > Actions > General > Workflow permissions > Read and write.

Note: data Yahoo Finance (unofficial) se aata hai. Ye investment advice nahi hai.
