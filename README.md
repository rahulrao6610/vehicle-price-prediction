# Vehicle price lab

**[Open the live vehicle price estimator](https://rahul-vehicle-price.streamlit.app/)**

An interactive Streamlit regression demo. Edit vehicle specifications to see a live estimate, export a prediction as CSV and explore model performance. The dashboard uses the original dataset's measurement and price units. Currency is unspecified.

## Run locally on Windows

Extract the ZIP and open the folder containing app.py in VS Code. Use Python 3.12 and PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_app.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Publish

Start in a fresh extraction. Install Git and GitHub CLI if missing. Restart VS Code after installation.

```powershell
winget install --id Git.Git -e
winget install --id GitHub.cli -e
```

Run `./publish.ps1` from the app folder. The script uses the active GitHub CLI account or opens sign-in, sets up Git authentication, commits the app files and pushes a new private repository named vehicle-price-prediction. It opens Streamlit Community Cloud. If scripts are restricted, use VS Code Source Control → Initialize Repository → Publish Branch → Publish to GitHub private repository in this fresh folder. Use main as the branch.

At [Streamlit Community Cloud](https://share.streamlit.io/) sign in with GitHub and grant access to the repository. Choose Create app and deploy from GitHub. Select your repository, main, app.py and Python 3.12 in Advanced settings. Deploy and copy the generated link. Review sharing permissions before distributing the link. A private deployment may require inviting viewers. Keep the repository private unless you have permission to release the trained model and source.

For subsequent changes use Git commits and push to main. Do not run the initial publishing script again.

## Evaluation

The source CSV describes 205 vehicles. The split groups cleaned vehicle names. The Extra Trees regressor uses 200 trees, 29 inputs derived from 24 fields, robust scaling, one-hot encoding and a log-transformed target. Real training examples performed best in the earlier augmentation experiment.

| Test metric on 45 vehicles | Value |
|---|---:|
| R² | 0.9340 |
| MAE | 1,319.91 |
| RMSE | 1,889.08 |
| MAPE | 9.61% |

These are results on one small split. The demo cannot establish current market prices. Inputs can describe unrealistic combinations. The UI provides one training example and training ranges. The serialized model contains learned information from the source.

## Rebuild

The included bundle was rebuilt from the original CSV with the selected settings. To reproduce the fit in a separate copy, run `python train.py "path/to/scrap price.csv"` from this folder in the project environment. This overwrites vehicle.joblib and checks predictions after reload. The raw CSV is excluded. Load only trusted joblib files. This bundle uses a different format from a standalone notebook pickle.
