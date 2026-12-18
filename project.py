import numpy as np
import pandas as pd
from common import clean, inject_errors, safe_div
CONFIG={"title":"Global Retail Intelligence & Customer 360 Analytics","subtitle":"Sales, profitability, customer segmentation and monthly retention","fact_file":"orders.csv","dim_file":"customers.csv","key":"order_id","filter":"region","chart":"Monthly revenue (USD)"}
def generate():
    rng=np.random.default_rng(42)
    d=pd.DataFrame({"customer_id":np.arange(101,401),"segment":rng.choice(["Consumer","Business","Premium"],300,p=[.55,.3,.15])})
    n=2400
    f=pd.DataFrame({"order_id":np.arange(1,n+1),"customer_id":rng.choice(d.customer_id,n),"order_date":pd.Timestamp("2025-01-01")+pd.to_timedelta(rng.integers(0,365,n),unit="D"),"region":rng.choice(["East","West","Central","South"],n),"revenue":rng.lognormal(4.7,.65,n).round(2)})
    f["cost"]=(f.revenue*rng.uniform(.45,.85,n)).round(2)
    return inject_errors(f,"order_id","customer_id"),d
def prepare(f,d):
    a,r,q=clean(f,d,"order_id","customer_id","order_date",["revenue","cost"],lambda x:{"negative_or_missing_amount":x.revenue.isna()|x.cost.isna()|x.revenue.lt(0)|x.cost.lt(0)|x.cost.gt(x.revenue)})
    a["profit"]=a.revenue-a.cost
    a["month"]=a.order_date.dt.to_period("M").astype(str)
    return a,r,q
def analyze(a):
    rev=a.revenue.sum(); profit=a.profit.sum()
    rfm=a.groupby("customer_id").agg(last_order=("order_date","max"),frequency=("order_id","nunique"),monetary=("revenue","sum")).reset_index()
    rfm["recency_days"]=(pd.Timestamp("2026-01-01")-rfm.last_order).dt.days
    rfm["segment"]=np.select([(rfm.recency_days<=60)&(rfm.frequency>=7),rfm.recency_days>120,rfm.frequency<=2],["Champions","At risk","Occasional"],default="Active")
    co=a[["customer_id","month"]].drop_duplicates().copy()
    co["cohort"]=co.groupby("customer_id").month.transform("min")
    co["month_index"]=(pd.PeriodIndex(co.month,freq="M")-pd.PeriodIndex(co.cohort,freq="M")).map(lambda x:x.n)
    cohort=co.groupby(["cohort","month_index"]).customer_id.nunique().rename("active_customers").reset_index()
    base=cohort.query("month_index==0").set_index("cohort").active_customers
    cohort["retention_pct"]=(100*cohort.active_customers/cohort.cohort.map(base)).round(2)
    monthly=a.groupby("month").agg(revenue=("revenue","sum"),profit=("profit","sum"),orders=("order_id","count")).reset_index()
    reg=a.groupby("region").agg(revenue=("revenue","sum"),profit=("profit","sum"),orders=("order_id","count")).reset_index()
    reg["margin_pct"]=(100*reg.profit/reg.revenue).round(2)
    return [{"label":"Revenue","value":round(rev,2),"unit":" USD"},{"label":"Orders","value":len(a)},{"label":"Customers","value":a.customer_id.nunique()},{"label":"Gross margin","value":round(100*safe_div(profit,rev),2),"unit":"%"},{"label":"Average order","value":round(safe_div(rev,len(a)),2),"unit":" USD"}],monthly[["month","revenue"]].rename(columns={"month":"label","revenue":"value"}),{"monthly_sales":monthly.round(2),"region_performance":reg.round(2),"customer_rfm":rfm.round(2),"retention_cohorts":cohort}
def verify(t,a,sql,reports):
    t.assertAlmostEqual(float(sql.revenue.iloc[0]),float(a.revenue.sum()),places=5)
    t.assertAlmostEqual(reports["customer_rfm"].monetary.sum(),a.revenue.sum(),places=1)
    t.assertTrue(reports["retention_cohorts"].retention_pct.between(0,100).all())
