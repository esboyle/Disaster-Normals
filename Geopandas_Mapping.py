import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import matplotlib.colors as mcolors
import seaborn as sns
import geopandas as gpd
from shapely.geometry import Polygon
import os
#import openpyxl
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
                 from dbo.SummaryMetrics_Annual_State
                 order by NormalYear, StateFIPS'''


# execute SQL query and store results in a pandas DataFrame
df = pd.read_sql(sql_query, conn)

df1 = df[(df['NormalYear']>= 1991 )&(df['NormalYear']<= 2020 )]
df2 = df[(df['NormalYear']>= 1961 )&(df['NormalYear']<= 1990 )]

means1 = df1.groupby(["StateFIPS","Postal_Code"],as_index=False).mean()
means2 = df2.groupby(["StateFIPS","Postal_Code"],as_index=False).mean()
means1 = means1.iloc[:,[0]+list(range(4,181))]
means2 = means2.iloc[:,[0]+list(range(4,181))]
means = means1 - means2
means['StateFIPS'] = means1["StateFIPS"]

# Conventional Normals
df = df[(df['NormalYear']>= 1991 )&(df['NormalYear']<= 2020 )]

means = df.groupby(["StateFIPS","Postal_Code"],as_index=False).mean()
sds = df.groupby(["StateFIPS","Postal_Code"],as_index=False).std()
percs20 = df.groupby(["StateFIPS","Postal_Code"],as_index=False).quantile(.20)
percs25 = df.groupby(["StateFIPS","Postal_Code"],as_index=False).quantile(.25)
percs40 = df.groupby(["StateFIPS","Postal_Code"],as_index=False).quantile(.40)
percs50 = df.groupby(["StateFIPS","Postal_Code"],as_index=False).quantile(.50)
percs60 = df.groupby(["StateFIPS","Postal_Code"],as_index=False).quantile(.60)
percs75 = df.groupby(["StateFIPS","Postal_Code"],as_index=False).quantile(.75)
percs80 = df.groupby(["StateFIPS","Postal_Code"],as_index=False).quantile(.80)
percs95 = df.groupby(["StateFIPS","Postal_Code"],as_index=False).quantile(.95)

means = means.iloc[:,[0]+list(range(4,181))]
sds = sds.iloc[:,[0]+list(range(4,181))]
percs20 = percs20.iloc[:,[0]+list(range(4,181))]
percs25 = percs25.iloc[:,[0]+list(range(4,181))]
percs40 = percs40.iloc[:,[0]+list(range(4,181))]
percs50 = percs50.iloc[:,[0]+list(range(4,181))]
percs60 = percs60.iloc[:,[0]+list(range(4,181))]
percs75 = percs75.iloc[:,[0]+list(range(4,181))]
percs80 = percs80.iloc[:,[0]+list(range(4,181))]
percs95 = percs95.iloc[:,[0]+list(range(4,181))]

#means.to_csv('MeanData.csv')



##################################### Get Shapefile data from Census Bureau
gdf = gpd.read_file('cb_2018_us_state_500k.shp')
gdf['StateFIPS'] = gdf['STATEFP'].astype(int)
gdf.head()

# this is how to plot a basic map
#gdf.plot()


################################### Merge dfs

gdf = pd.merge(gdf,means, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right')
gdf = pd.merge(gdf,sds, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right', suffixes=('_means','_stds'))
gdf = pd.merge(gdf,percs20, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right')
gdf = pd.merge(gdf,percs25, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right', suffixes=('_20','_25'))
gdf = pd.merge(gdf,percs40, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right')
gdf = pd.merge(gdf,percs50, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right', suffixes=('_40','_50'))
gdf = pd.merge(gdf,percs60, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right')
gdf = pd.merge(gdf,percs75, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right', suffixes=('_60','_75'))
gdf = pd.merge(gdf,percs80, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right')
gdf = pd.merge(gdf,percs95, left_on=('StateFIPS'), right_on=('StateFIPS'), how = 'right', suffixes=('_80','_95'))

#gdf = gdf[gdf['StateFIPS'] <= 56]
#gdf.to_csv('AllData.csv')

# = pd.DataFrame(list(gdf.columns))
#metrics.to_csv('metrics.csv')
################################### Set up color scheme for mapping

def makeColorColumn(gdf, variable, vmin, vmax):
    # Calculate quartile cutoffs
    quartiles = np.percentile(gdf[variable], [20, 40, 60, 80])
    # Define the cutoff values based on quartiles
    cutoffs = [gdf[variable].min()] + list(quartiles) + [gdf[variable].max()]
    #cutoffs = [0, 150e6, 300e6, 600e6, 1200e6] + [max(2e9, gdf[variable].max())]
    #cutoffs = [0, 10, 30, 60, 90, 365]
    # Create a list of colors for each quartile
    colors = plt.cm.YlOrBr(np.linspace(0, 1, 5)) #plt.cm.YlOrBr(np.linspace(0, 1, 5))RdYlGn_r
    # Convert RGBA color arrays to hex color codes
    color_codes = [mcolors.rgb2hex(color) for color in colors]

    # Assign colors based on quartiles
    gdf['value_determined_color'] = pd.cut(gdf[variable], bins=cutoffs, labels=color_codes, include_lowest=True)
    
    return gdf

font_props = fm.FontProperties(weight='bold')

#################################### Start mapping!
to_map = [11,12,15,16,17,20,26,27,30, 109, 110, 111, 112, 113, 114, 115, 124, 125, 126, 127, 128, 129, 130, 131, 172, 173, 174, 175, 176, 177, 178, 179]
to_map = [110, 111, 112, 113, 114, 115, 124, 125, 126, 127, 128, 129, 130, 131, 172, 173, 174, 175, 176, 177, 178, 179]


# The 4 plots melanie asked for, plus an alternate for % if we cant decide
# Mean total, sd total,  median total, 80% total, 95% total
to_map = [15, 192, 900, 1431, 1608]
# Daily exceedance maps
to_map = [101,102,103,104,105]


#108 threw an error
for met in to_map:
    
    col = gdf.columns[met]
    # **************************
    # set the value column that will be visualised
    variable = col
    
    # make a column for value_determined_color in gdf
    # set the range for the choropleth values with the upper bound the rounded up maximum value
    vmin, vmax = gdf[col].min(), gdf[col].max() #math.ceil(gdf.pct_food_insecure.max())
    # Choose the continuous colorscale "YlOrBr" from https://matplotlib.org/stable/tutorials/colors/colormaps.html
    colormap = "YlOrBr" #"YlOrBr" #
    gdf = makeColorColumn(gdf,variable,vmin,vmax)
    
    # create "visframe" as a re-projected gdf using EPSG 2163 for CONUS
    #gdf.crs = 'epsg:2163'
    visframe = gdf.to_crs('epsg:2163')


    # create figure and axes for Matplotlib
    #plt.figure(dpi=600) 
    fig, ax = plt.subplots(1, figsize=(18, 14))
    # remove the axis box around the vis
    ax.axis('off')
    
    # set the font for the visualization to Helvetica
    #hfont = {'fontname':'Helvetica'}
    
    # add a title and annotation
    #ax.set_title('Median Annual Total Loss', fontdict={'fontsize': '42', 'fontweight' : '1'}) #, **hfont
    
    # Create colorbar legend
    fig = ax.get_figure()
    # add colorbar axes to the figure
    # This will take some iterating to get it where you want it [l,b,w,h] right
    # l:left, b:bottom, w:width, h:height; in normalized unit (0-1)
    #cbax = fig.add_axes([0.89, 0.21, 0.03, 0.31])   
    
    #cbax.set_title('Quintiles', fontdict={'fontsize': '15', 'fontweight' : '0'}, pad=30) #, **hfont
    
    # # add color scale
    # sm = plt.cm.ScalarMappable(cmap=colormap, \
    #                  norm=plt.Normalize(vmin=vmin, vmax=vmax))
    # # reformat tick labels on legend
    # sm._A = []
    # comma_fmt = FuncFormatter(lambda x, _: f'{x:.2f}') #FuncFormatter(lambda x, p: format(x/100, '.0%'))
    # fig.colorbar(sm, cax=cbax, format=comma_fmt)
    # tick_font_size = 16
    # cbax.tick_params(labelsize=tick_font_size)
    
    sm = plt.cm.ScalarMappable(cmap=colormap, norm=plt.Normalize(vmin=vmin, vmax=vmax))
    sm._A = []
    #fig.colorbar(sm, cax=cbax, format='')
    #fig.colorbar(sm, cax=cbax, ticks=[]) 
    
    # Calculate quartile cutoffs
    quartiles = np.percentile(gdf[variable], [0, 20, 40, 60, 80, 100])
    #quartiles = [0, 150e6, 300e6, 600e6, 1200e6, 1e10]
    #quartiles = [0, 10, 30, 60, 90, 365]
    
    # Create a list of colors for each quartile
    colors = list(plt.cm.YlOrBr(np.linspace(0, 1, 5)))
    
    # bucket_labels = [f'\${quartiles[0]/1000000:.0f} M'+' - '+f'\${quartiles[1]/1000000:.0f} M', #'$0 M - '+f'\${quartiles[1]/1000000:.2f} M', 
    #                   f'\${quartiles[1]/1000000:.0f} M'+' - '+f'\${quartiles[2]/1000000:.0f} M', 
    #                   f'\${quartiles[2]/1000000:.0f} M'+' - '+f'\${quartiles[3]/1000000:.0f} M',
    #                   f'\${quartiles[3]/1000000:.0f} M'+' - '+f'\${quartiles[4]/1000000:.0f} M',
    #                   f'\${quartiles[4]/1000000:.0f} M'+' - '+f'\${quartiles[5]/1000000:.0f} M']
    
    bucket_labels = [ '0 - '+f'{quartiles[1]:.0f}', 
                      f'{quartiles[1]:.0f} '+' - '+f'{quartiles[2]:.0f} ', 
                      f'{quartiles[2]:.0f} '+' - '+f'{quartiles[3]:.0f} ',
                      f'{quartiles[3]:.0f} '+' - '+f'{quartiles[4]:.0f} ',
                      f'{quartiles[4]:.0f} '+' - '+f'{quartiles[5]:.0f} ']
    
    # bucket_labels = [ '\$0 - '+f'\${quartiles[1]:.0f}', 
    #                   f'\${quartiles[1]:.0f} '+' - '+f'\${quartiles[2]:.0f} ', 
    #                   f'\${quartiles[2]:.0f} '+' - '+f'\${quartiles[3]:.0f} ',
    #                   f'\${quartiles[3]:.0f} '+' - '+f'\${quartiles[4]:.0f} ',
    #                   f'\${quartiles[4]:.0f} '+' - '+f'\${quartiles[5]:.0f} ']
    # #Add color swatches
    bar_height = 0.5 
    #for i, color in enumerate(colors):
    #    y = i * (bar_height)
    #    cbax.add_patch(mpatches.Rectangle((0, y), 1, bar_height, color=color))
    #    cbax.text(1.1, y+.25, bucket_labels[i] , ha='left', va='center', fontproperties=font_props) #f'{i+1} Quantile'
    
    # Set tick labels and font size
    tick_labels =  [''] * 6#['', '', '', '', '', ''] #[f'{q:.2f}' for q in quartiles]
    #cbax.set_yticks(np.arange(0, 6)+ bar_height/2) 
    tick_font_size = 16
    #cbax.set_yticklabels(tick_labels, fontsize=tick_font_size, fontproperties=font_props)
    #cbax.tick_params(axis='both', length=0)
    #cbax.yaxis.set_ticks_position('right')
    
    #cbax.set_xlim(0, bar_width)
    #cbax.set_ylim(0, 5 + bar_height)

    #cbax.set_xticks([])
    # for i, color in enumerate(colors):
    #     cbax.add_patch(mpatches.Rectangle((0, i), 1, 1, color=color))
    #     # Add custom labels next to each rectangle
    #     cbax.text(1.1, i + 0.5, f'Label {i+1}', ha='left', va='center')
    
    # Remove tick labels and ticks
    #cbax.set_yticks([])
    #cbax.set_yticklabels([])
    
    
    
    # Remove the colorbar outline
    #cbax.spines['left'].set_visible(False)
    #cbax.spines['right'].set_visible(False)
    #cbax.spines['top'].set_visible(False)
    #cbax.spines['bottom'].set_visible(False)
    
    # annotate the data source, date of access, and hyperlink
    # ax.annotate("Data: SHELDUS Database https://cemhs.asu.edu/sheldus", xy=(0.22, .085), xycoords='figure fraction', fontsize=14, color='#555555')
    
    
    # create map
    # Note: we're going state by state here because of unusual coloring behavior when trying to plot the entire dataframe using the "value_determined_color" column
    for row in visframe.itertuples():
        if row.STUSPS not in ['AK','HI']:
            vf = visframe[visframe.STUSPS==row.STUSPS]
            c = gdf[gdf.STUSPS==row.STUSPS][0:1].value_determined_color.item()
            vf.plot(color=c, linewidth=0.8, ax=ax, edgecolor='0.8')
            
            
    
    # add Alaska
    akax = fig.add_axes([0.1, 0.17, 0.2, 0.19])   
    akax.axis('off')
    # polygon to clip western islands
    polygon = Polygon([(-170,50),(-170,72),(-140, 72),(-140,50)])
    alaska_gdf = gdf[gdf.STUSPS=='AK']
    alaska_gdf.clip(polygon).plot(color=gdf[gdf.STUSPS=='AK'].value_determined_color, linewidth=0.8,ax=akax, edgecolor='0.8')
    
    
    # add Hawaii
    hiax = fig.add_axes([.28, 0.20, 0.1, 0.1])   
    hiax.axis('off')
    # polygon to clip western islands
    hipolygon = Polygon([(-160,0),(-160,90),(-120,90),(-120,0)])
    hawaii_gdf = gdf[gdf.STUSPS=='HI']
    hawaii_gdf.clip(hipolygon).plot(color=hawaii_gdf['value_determined_color'], linewidth=0.8,ax=hiax, edgecolor='0.8') # column=variable, 
    
    
    plt.show()
    fig.savefig(col+'_2024.png',dpi=400, bbox_inches="tight")
    # bbox_inches="tight" keeps the vis from getting cut off at the edges in the saved png
    # dip is "dots per inch" and controls image quality.  Many scientific journals have specifications for this
    # https://stackoverflow.com/questions/16183462/saving-images-in-python-at-a-very-high-quality
    

    
    # Create a separate figure and axes for the legend
    legend_fig, legend_ax = plt.subplots(figsize=(3, 5))  # Adjust the figsize as needed

    # Add color swatches to the legend axes
    bar_height = 0.5 
    for i, color in enumerate(colors):
        y = i * (bar_height)
        legend_ax.add_patch(mpatches.Rectangle((0, y), .2, bar_height, color=color))
        legend_ax.text(.3, y+.25, bucket_labels[i], ha='left', va='center', fontproperties=font_props)
    
    # Set tick labels and font size for the legend axes
    tick_labels = [''] * 6
    tick_font_size = 16
    legend_ax.set_yticks(np.arange(0, 6) + bar_height/2)
    legend_ax.set_yticklabels(tick_labels, fontsize=tick_font_size, fontproperties=font_props)
    legend_ax.tick_params(axis='both', length=0)
    legend_ax.yaxis.set_ticks_position('right')
    legend_ax.set_xticks([])
    legend_ax.axis('off')
    
    # Save the legend as a separate image
    #legend_filename = met+'_exceed_legend.png'  # Specify the filename and extension for the legend
    #legend_fig.show()
    #legend_fig.savefig(legend_filename, dpi=300, bbox_inches="tight")  # Adjust the dpi value and bbox_inches as needed
    
    # Close the legend figure to free up resources
    #plt.close(legend_fig)
    legend_fig.savefig('Legend_'+col+'_2024.png',dpi=400, bbox_inches="tight")


    
    
    







