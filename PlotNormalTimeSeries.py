import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import matplotlib.colors as mcolors
import seaborn as sns
import geopandas as gpd
from shapely.geometry import Polygon
import os
import openpyxl
import math
import pyodbc 
import matplotlib.patches as mpatches
import matplotlib.font_manager as fm


##################################### Get SHELDUS Data from DB
conn = pyodbc.connect('Driver={ODBC Driver 17 for SQL Server};'
                      'Server=ESSIES-LAPTOP\SQLEXPRESS;'
                      'Database=SHELDUS;'
                      'Trusted_Connection=yes;')


sql_query = '''Select *
                 from dbo.SummaryMetrics_Annual_US
                 order by NormalYear'''


# execute SQL query and store results in a pandas DataFrame
df = pd.read_sql(sql_query, conn)


# Conventional Normals Scatter Plot
df = df[(df['NormalYear']>= 1961 )&(df['NormalYear']<= 1990 )]


upper = df['AnnualAgg_TotalLosses_CPIAdj'].mean() +df['AnnualAgg_TotalLosses_CPIAdj'].std() #+ 1.96*df['AnnualAgg_TotalLosses_CPIAdj'].std()/np.sqrt(30)
lower = df['AnnualAgg_TotalLosses_CPIAdj'].mean() -df['AnnualAgg_TotalLosses_CPIAdj'].std() #- 1.96*df['AnnualAgg_TotalLosses_CPIAdj'].std()/np.sqrt(30)


# Create a scatterplot with Matplotlib and customize it with Seaborn
plt.figure(figsize=(8, 6))  # Adjust the figure size

# Create the scatterplot
sns.scatterplot(x=df['NormalYear'], y=df['AnnualAgg_TotalLosses_CPIAdj'], color='blue', alpha=0.6, s=80) #, label='Data Points')

plt.plot(df['NormalYear'], [upper]*len(df), color = 'blue')
plt.plot(df['NormalYear'],  [lower]*len(df), color = 'blue')
# Add labels and a title
plt.xlabel('Year')
plt.ylabel('Annual Total Loss (Billions)')
#plt.title('Total Annual Loss')

# Add a grid
plt.grid(False)

# Customize the appearance
#sns.set(style='whitegrid')  # Use a white grid background
#sns.despine()  # Remove the top and right spines

# Add a legend
#plt.legend()

# Set custom y-axis ticks for values in billions
custom_ticks = [0, 11.1e9, 33.2e9, 50e9, 100e9,  150e9, 200e9]  # Specify the desired tick values in billions
plt.yticks(custom_ticks, ['','11.1 B', '33.2 B', '50 B', '100 B','150B', '200B'])


#plt.savefig('referencescatter.png', dpi = 300)
# Show the plot
plt.show()




mdf = pd.read_csv('MonthlyTotalLoss.csv')


plt.figure(figsize=(8, 6))  # Adjust the figure size
plt.rcParams.update({'font.size': 16})

months = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
plt.bar(months, mdf['Mean'])
plt.errorbar(months, mdf['Mean'], yerr=mdf["SD"]/np.sqrt(30), fmt="o", color="black")

custom_ticks = [0, 2e9, 4e9, 6e9, 8e9,  10e9, 12e9,14e9,16e9, 18e9, 20e9]  # Specify the desired tick values in billions
plt.yticks(custom_ticks, ['0','2 B','4 B','6 B','8 B','10 B','12 B','14 B','16 B','18 B','20 B'])

plt.xlabel('Month')
plt.ylabel('Average Monthly Total Loss (Billions)')
#plt.title('Total Annual Loss')

# Add a grid
plt.grid(False)

#plt.show()
plt.savefig('monthbar.png', dpi = 300)





ddf = pd.read_csv('DOYCum.csv')

days = list(range(1,366))


plt.figure(figsize=(8, 6))  # Adjust the figure size
plt.rcParams.update({'font.size': 16})


plt.bar(days, ddf['CumMean'], width = 1)
#plt.errorbar(months, mdf['Mean'], yerr=mdf["SD"]/np.sqrt(30), fmt="o", color="black")

custom_ticks = [0, 5e9, 10e9, 15e9, 20e9, 25e9, 30e9, 35e9, 40e9, 45e9]  # Specify the desired tick values in billions
plt.yticks(custom_ticks, ['0','5 B','10 B','15 B','20 B','25 B','30 B','35 B','40 B','45 B'])

plt.xlabel('Day of Year')
plt.ylabel('Average Annual Total Loss (Billions)')
#plt.title('Total Annual Loss')

# Add a grid
plt.grid(False)

#plt.show()
plt.savefig('daily_curve.png', dpi = 300)




### Get daily cumulative plots for Louisiana
df = pd.read_csv('LouisianaDaily.csv')

df= df.groupby(['EventYear', 'Month'])['DailyAggTotalLosses_CPIAdj'].sum().reset_index()

df['Cum'] = df.groupby(['EventYear'])['DailyAggTotalLosses_CPIAdj'].cumsum()


df2016 = df[df['EventYear']==2016]
df2017 = df[df['EventYear']==2017]
df2018 = df[df['EventYear']==2018]
df2019 = df[df['EventYear']==2019]
df2020 = df[df['EventYear']==2020]
df2021 = df[df['EventYear']==2021]
 
#Reference normals
ref = df[(df['EventYear']>= 1961 )&(df['EventYear']<= 1990 )]
ref_means = ref.groupby(['Month'])['Cum'].mean()

cont = df[(df['EventYear']>= 1991 )&(df['EventYear']<= 2020 )]
con_means = cont.groupby(['Month'])['Cum'].mean()



months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


plt.figure(figsize=(8, 6))  # Adjust the figure size

plt.plot(months, con_means,linewidth=2.5, color = 'black', label='Conventional Normal', linestyle = 'solid')
plt.plot(months, ref_means, linewidth=2.5, color = 'black', label='Reference Normal', linestyle = 'dashed')
plt.plot(months, df2016['Cum'], color = 'grey', label='2016')
#plt.plot(months, df2017['Cum'], color = 'red', label='2017')
#plt.plot(months, df2018['Cum'], color = 'orange', label='2018')
plt.plot(months, df2019['Cum'], color = 'grey', label='2019', linestyle = 'dashed')
plt.plot(months, df2020['Cum'], color = 'grey', label='2020', linestyle = 'dotted')
plt.plot(months, df2021['Cum'], color = 'grey', label='2021', linestyle = 'dashdot')

custom_ticks = [0, 2e9, 4e9, 6e9, 8e9,  10e9, 12e9,14e9,16e9]  # Specify the desired tick values in billions
plt.yticks(custom_ticks, ['0','$2 B','$4 B','$6 B','$8 B','$10 B','$12 B','$14 B','$16 B'])
#plt.legend(loc="upper left")

plt.xlabel('Month')
plt.ylabel('2020 USD')
plt.title('Year-to-Date Total Annual Loss for Louisiana')

# Add a grid
plt.grid(False)

plt.savefig('louisiana_nolegend.png', dpi = 300)


plt.savefig('louisiana.png', dpi = 300)

#plt.show()

