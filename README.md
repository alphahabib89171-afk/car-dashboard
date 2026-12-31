# Classic Cars Dashboard, 1984-1989

**Live dashboard:** https://car-dashboard-brrhtsou8qhanuuszbqoxb.streamlit.app

## Install and run
    pip install -r requirements.txt
    streamlit run streamlit_app.py

A Gradio version can also be run with: python app.py

## Dataset
- File: data/big_epa_cars.csv
- Download: https://github.com/rfordatascience/tidytuesday/tree/master/data/2019/2019-10-15
- Original source: US EPA, https://www.fueleconomy.gov
- License: US government data (public domain)

## Cleaning
Selected model years 1984-1989, kept and renamed the relevant columns,
removed duplicates, set missing text to Unknown, and filled missing
cylinders and engine size with the median.

## Main insights
1. Small station wagons had the highest average fuel economy (24.3 MPG) and
   standard pickup trucks the lowest (15.1 MPG), among classes with at least
   100 records.
2. Bigger engines went with lower fuel economy. The correlation between engine
   size and combined MPG is -0.74.
3. Chevrolet had the most records (1,101), followed by Dodge (846) and Ford (817).
4. Average combined MPG fell slightly, from 19.8 in 1984 to 19.1 in 1989.

## Limitations
One record is a model version, not a car sold. The data covers only 1984 to
1989, and these results do not show what caused the differences.
