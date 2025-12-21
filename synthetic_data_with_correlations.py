import numpy as np
import pandas as pd
from datetime import datetime

import matplotlib.pyplot as plt
import seaborn as sns


np.random.seed(42)
N = 5000

# --- Feature 1: Age ---
ages = []
for _ in range(N):
    u = np.random.uniform(0, 1)
    if u < 0.3:
        ages.append(np.random.randint(18, 35))
    elif u < 0.75:
        ages.append(np.random.randint(35, 55))
    else:
        ages.append(np.random.randint(55, 91))

# --- Feature 2: Gender ---
genders = np.random.choice(["Male", "Female"], size=N, p=[0.6, 0.4])

# --- Feature 3: Education ---
educations = np.random.choice(
    ["High school", "Bachelor", "Master"],
    size=N,
    p=[0.35, 0.45, 0.20]
)

# --- Feature 4: Marital Status ---
maritals = np.random.choice(
    ["Married", "Single", "Divorced", "Widowed"],
    size=N,
    p=[0.72, 0.20, 0.06, 0.02]
)

# --- Feature 5: Investment Goal (correlated with age)
investment_goals = []
for age in ages:
    if age < 30:
        goals_probs = [0.30, 0.30, 0.25, 0.15]
    elif age < 50:
        goals_probs = [0.55, 0.20, 0.15, 0.10]
    else:
        goals_probs = [0.75, 0.10, 0.05, 0.10]
    investment_goals.append(np.random.choice(["Retirement", "Home purchase", "Child education", "Other"], p=goals_probs))

# --- Feature 6: Household Size (correlated with marital & goal) ---
household_size = []
for marital, goal in zip(maritals, investment_goals):
    if marital == "Single":
        household_size.append(np.random.choice([1, 2], p=[0.85, 0.15]))
    elif marital == "Married":
        if goal == "Child education":
            household_size.append(np.random.choice([3, 4], p=[0.7, 0.3]))
        else:
            household_size.append(np.random.choice([2, 3, 4], p=[0.4, 0.35, 0.25]))
    else:
        household_size.append(np.random.choice([1, 2, 3], p=[0.6, 0.3, 0.1]))

# --- Feature 7: Income (age, education, household size) ---
incomes = []
for age, edu, hsize in zip(ages, educations, household_size):
    if age < 25:
        base_income = np.random.randint(20000, 40000)
    elif age < 35:
        base_income = np.random.randint(30000, 70000)
    elif age < 50:
        base_income = np.random.randint(50000, 150000)
    else:
        base_income = np.random.randint(40000, 120000)
    if edu == "Bachelor":
        base_income *= np.random.uniform(1.10, 1.30)
    elif edu == "Master":
        base_income *= np.random.uniform(1.30, 1.55)
    income = base_income / (1 + 0.15 * max(hsize - 1, 0))
    incomes.append(int(min(income, 300000)))


# --- Feature 8: Investment Time Horizon (goal, age, household size) ---
time_horizon = []
for goal, age, hsize in zip(investment_goals, ages, household_size):
    if goal == "Retirement":
        if age > 50:
            horizon = np.random.randint(3, 15)
        else:
            horizon = np.random.randint(5, 40)
    elif goal == "Child education":
        horizon = np.random.randint(3, 18)
    elif goal == "Home purchase":
        horizon = np.random.randint(2, 10)
    else:
        horizon = np.random.randint(1, 10)
    time_horizon.append(horizon)

# --- Feature 9: Investment Capital Size (income, household size, age) ---
capitals = []
for income, hsize, age in zip(incomes, household_size, ages):
    if income < 50000:
        base_capital = np.random.randint(2000, 30000)
    elif income < 100000:
        base_capital = np.random.randint(10000, 80000)
    elif income < 150000:
        base_capital = np.random.randint(30000, 250000)
    else:
        base_capital = np.random.randint(80000, 1000000)
    # Older and smaller household, generally higher investable capital
    adj = 1 + 0.15 * (hsize - 1) - 0.12 * ((age - 35) / 80)  # Age/ household correction
    capital = base_capital / max(adj, 0.7)
    capitals.append(int(capital))

# --- Feature 10 financial involvement below, then use it here.
fin_involve_levels = ["Low", "Medium", "High"]
fin_involve_probs = [0.20, 0.48, 0.32]
financial_involvement = np.random.choice(fin_involve_levels, size=N, p=fin_involve_probs)

# --- Feature 11: Risk Tolerance (income, capital, experience, financial involvement, education, age, marital) ---
risk_tolerance = []
for edu, income, cap, age, marital, fin_inv in zip(educations, incomes, capitals, ages, maritals,
                                                   financial_involvement):
    base = 0
    # Education, income, capital, and involvement all raise risk tolerance
    base += {"High school": 0, "Bachelor": 1, "Master": 2}[edu]
    base += income // 50000
    base += cap // 100000
    base += {"Low": 0, "Medium": 1, "High": 2}[fin_inv]
    if age < 30:
        base += 2
    elif age < 45:
        base += 1
    marital_map = {"Single": 2, "Married": 1, "Divorced": 0, "Widowed": -1}
    base += marital_map[marital]
    # Map ranges to categories:
    if base >= 7:
        risk = "High"
    elif base >= 4:
        risk = "Medium"
    else:
        risk = "Low"
    risk_tolerance.append(risk)


# --- Feature 12: Experience (Age-constrained and edjucation)
experience_years = []
for age, edu in zip(ages, educations):
    max_years = max(age - 18, 0)
    if edu == "High school":
        max_exp = max_years
    elif edu == "Bachelor":
        max_exp = max(max_years - 4, 0)
    else:
        max_exp = max(max_years - 6, 0)
    experience_years.append(np.random.randint(0, max_exp + 1))

# --- Compose dataframe ---
df = pd.DataFrame({
    "Age": ages,
    "Gender": genders,
    "Education": educations,
    "MaritalStatus": maritals,
    "HouseholdSize": household_size,
    "Income": incomes,
    "InvestmentGoal": investment_goals,
    "InvestmentHorizon": time_horizon,
    "InvestmentCapital": capitals,
    "RiskTolerance": risk_tolerance,
    "FinancialInvolvement": financial_involvement,
    "ExperienceYears": experience_years
})

# --- Save and view ---
csvfilename = f"./synthetic_investor_data_{datetime.now().strftime('%Y%m%d%H%M%S')}.csv"
df.to_csv(csvfilename, index=False)

print(df.head(30))


# # סטיילינג גרפים
# sns.set_theme(style="whitegrid")

# # סיכום כללי ודיסקריפטיבי של הדאטה פריים
# print(df.describe(include='all'))

# # התפלגות גיל
# plt.figure(figsize=(10,6))
# sns.histplot(df['Age'], bins=30, kde=True)
# plt.title('התפלגות גיל')
# plt.show()

# # התפלגות הכנסה
# plt.figure(figsize=(10,6))
# sns.histplot(df['Income'], bins=30, kde=True)
# plt.title('התפלגות הכנסה')
# plt.show()

# # התפלגות הון להשקעה
# plt.figure(figsize=(10,6))
# sns.histplot(df['InvestmentCapital'], bins=30, kde=True)
# plt.title('התפלגות הון להשקעה')
# plt.show()

# # התפלגות HouseholdSize
# plt.figure(figsize=(8,5))
# sns.countplot(x='HouseholdSize', data=df)
# plt.title('התפלגות גודל משק בית')
# plt.show()

# # התפלגות InvestmentGoal
# plt.figure(figsize=(8,5))
# sns.countplot(y='InvestmentGoal', data=df)
# plt.title('התפלגות מטרות השקעה')
# plt.show()

# # בדיקת קשר בין גיל למטרת השקעה (boxplot)
# plt.figure(figsize=(10,6))
# sns.boxplot(x='InvestmentGoal', y='Age', data=df)
# plt.title('קשר בין מטרת השקעה לגיל')
# plt.show()

# # קשר בין הכנסה לגודל משק בית (boxplot)
# plt.figure(figsize=(10,6))
# sns.boxplot(x='HouseholdSize', y='Income', data=df)
# plt.title('קשר בין גודל משק בית להכנסה')
# plt.show()

# # קשר בין סובלנות סיכון לגיל (countplot עם יחס)
# plt.figure(figsize=(10,6))
# sns.countplot(x='RiskTolerance', hue='Age', data=df)
# plt.title('סובלנות סיכון לפי קבוצות גיל')
# plt.show()

# # קורלציה בין כל הפיצרים הקונטינואוסיים (Age, Income, InvestmentCapital, ExperienceYears, InvestmentHorizon)
# numeric_features = ['Age', 'Income', 'InvestmentCapital', 'ExperienceYears', 'InvestmentHorizon']
# plt.figure(figsize=(10,8))
# sns.heatmap(df[numeric_features].corr(), annot=True, cmap='coolwarm')
# plt.title('מפת קורלציה בין משתנים מספריים')
# plt.show()

# # סיכום קטגוריות ושליחת דוגמאות ליחסים בין משתנים קטגוריים
# print(df.groupby('FinancialInvolvement')['RiskTolerance'].value_counts(normalize=True).unstack())
# print(df.groupby('MaritalStatus')['RiskTolerance'].value_counts(normalize=True).unstack())