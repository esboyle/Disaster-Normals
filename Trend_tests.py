
#perform Mann-Kendall Trend Test
import pandas as pd
import pymannkendall as mk



tdf = pd.read_csv('TestData.csv')

fips =tdf['postal_code'].unique()
mks = []
trends = []
for i in fips:
    sub = tdf[tdf['postal_code']== i]
    test = mk.original_test(sub['TotalLoss'])
    trend = test[0]
    pval = test[2]
    trends += [trend]
    mks += [pval]
    
    
results_df = pd.DataFrame([fips, trends, mks]).transpose()
results_df.columns = ['State', 'Trend', 'P-value']
results_df['SigChange'] = results_df['P-value']< .05
    
results_df.to_csv('ManKenTrend.csv')



plt.scatter(sub.NormalYear, sub.TotalLoss)


