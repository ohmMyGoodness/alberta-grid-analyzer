# Alberta-grid-analyzer
Menu-driven Python tool for cleaning, filtering, analyzing, and visualizing Alberta electricity price and demand data from AESO's Historical Pool Price reports.

I built this for a course assignment with an open topic. I chose Alberta's grid because because I'm interested in the economics of power systems.

Example: (price-and-demand-2023-vs-2025.png) <- "Average daily demand and average monthly pool price in Alberta, 2023 and 2025"

What the data shows:
    Alberta's average pool price fell by about two thirds between 2023 and 2025, while average demand rose about 5%.
    Average price ($/MWh):  2023: 133.63 2025:	43.68
    Average price, 5 pm to 10 pm ($/MWh): 2023: 218.50 2025: 88.32
    Average demand (MW): 2023: 9,851 2025: 10,316
    Peak demand (MW): 2023: 11,572 2025: 12,785
    Evenings stayed expensive in both years. In 2025, the average price between 5 pm and 10 pm was about twice the average for the whole year.

Features:
    Load and clean one or more AESO price reports
    Filter by price, date, hour or demand
    Calculate the minimum, maximum and mean price and demand
    Graph average daily demand and average monthly price, with each year shown separately
    Export the data to CSV and the graph to PNG

Getting started:
    1. You need Python 3.
    2. git clone https://github.com/ohmMyGoodness/alberta-grid-analyzer.git
    3. cd alberta-grid-analyzer
    4. pip install -r requirements.txt
    5. Get the data
    6. The tool reads AESO's Historical Pool Price report as a CSV file. This link takes you to the Reports Page:
        http://ets.aeso.ca/
    To get another year, select the "historical" tab on the left-most column menu, select "--Pool Price", CSV format, and a date range using the MM/DD/YYYY format (End date not included). Save the file in the same folder as main.py, with a name such as 2025.csv.

Running the program:

    python main.py

    Choose option 1 and enter the file name. You can then use the rest of the menu:
    1. Load AESO dataset
    2. View dataset summary
    3. Filter and explore data
    4. Perform calculations
    5. Generate visualizations
    6. Export analysis results
    7. Exit
    To reproduce the evening prices above, load the 2023 and 2025 files. Choose option 3, filter by hour from 17 to 21, then choose option 4.

How it works
    main.py runs the menu and keeps track of the loaded and filtered data.
    analyzer_functions.py does the loading, filtering, calculations, graphs and exports.
    AESO labels each hour by when it ends, from 1 to 24. The tool converts this to the hour it begins, from 0 to 23, so hour 17 means 5 pm to 6 pm. It also handles the extra hour AESO marks with * when daylight saving time ends, and drops hours that have no data yet.

Current limits
    Only one filter applies at a time. A new filter replaces the last one.
    The graphs show daily and monthly averages, so short price spikes are smoothed out.
    The tool reads only the Historical Pool Price report format.

Data and license
    The data comes from AESO and is not included in this repository. This project is not affiliated with AESO. The code is available under the MIT License.