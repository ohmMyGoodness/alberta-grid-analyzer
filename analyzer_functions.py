import os
import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

def menu_loader():
    """Loads the navigation menu for the user
    This function handles menu printing and selection
    
    Args:
        None
    
    Returns:
        int: the validated user navigation selection
    """
    valid_inputs = [1,2,3,4,5,6,7]
    menu_loop = True
    menu_input = 0
    print("====================================\nALBERTA POWER GRID DATA ANALYSIS TOOL\n")
    while menu_loop:
        print('====================================\n1. Load AESO dataset\n2. View dataset summary\n3. Filter and explore data\n4. Perform calculations\n5. Generate visualizations\n6. Export analysis results\n7. Exit\n')
        menu_input = input(f"Enter your selection (1-7): ").strip()
        if menu_input.isdigit() and int(menu_input) in valid_inputs:
            menu_loop = False
            menu_input = int(menu_input)
        else: 
            print("Invalid selection, please enter 1-7")
    return menu_input

def filename_validator(csv):
    """Validated the file selected by the user will load
            This function confirms the file selected is a csv
            
            Args:
                csv: A string containing the file name of the CSV file
            
            Returns:
                Bool: A True or False value confirming the file is a CSV
    """
    return csv.endswith('.csv') and os.path.isfile(csv)

def load_data(filename):
    """Loads and cleans data from a csv file
    This function takes a csv file name and builds that data into a clean dataframe
    
    Args:
        filename (string): the file name of a csv file as a string 
    Returns:
        grid_data (dataframe): the formatted and cleaned data from the csv file
    """
    # Cuts the rows above the column names after reading the csv file
    grid_data = pd.read_csv(filename, skiprows=4, na_values="-")
    grid_data = grid_data.dropna()

    # Standardizing the column headers for easier analysis with 1+ datasets
    grid_data = grid_data.set_axis(['Full_Date', 'Price', 'Moving_Average_30Day', 'Alberta_Power_Demand'], axis= 1)

    # Splitting and cleaning the Date column into Date and Hour beginning 
    grid_data[['Date', "Hour_Beginning"]] = grid_data['Full_Date'].str.split(' ', expand=True)
    grid_data = grid_data.drop(columns='Full_Date')
    grid_data = grid_data[['Date', 'Hour_Beginning', 'Price','Moving_Average_30Day', 'Alberta_Power_Demand']]
    grid_data['Hour_Beginning'] = grid_data["Hour_Beginning"].str.strip("*")

    # Correcting column data types
    grid_data['Hour_Beginning'] = grid_data['Hour_Beginning'].astype(int)
    grid_data['Hour_Beginning'] = grid_data['Hour_Beginning'] - 1
    grid_data['Price'] = grid_data['Price'].astype(float)
    grid_data['Moving_Average_30Day'] = grid_data['Moving_Average_30Day'].astype(float)
    grid_data['Alberta_Power_Demand'] = grid_data['Alberta_Power_Demand'].astype(float)
    grid_data['Date'] = pd.to_datetime(grid_data['Date'], format='%m/%d/%Y')

    return grid_data

def data_filter(low_value, high_value, column, datasets):
    """Creates a new list of filtered data
        This function keeps the rows from the original datasets that fit the give column parameters
        
        Args:
            low_value (float, timestamp or None): the boundary that will act as the low edge when filtering the data
            high_value (float, timestamp or None): the boundary that will act as the high edge when filtering the data
            column (String): the column that the dataset is being filtered by
            datasets (list): the original list of dataframes
        
        Returns:
            filtered_datasets (list): a list of dataframes that have been reduced to fit the above parameters
    """
    filtered_datasets = []
    # Check there is data and that the column exists
    if (len(datasets) == 0) or (column not in datasets[0].columns):
        return None

    # Reducing rows by only keeping those within bounds
    for dataset in datasets:
        keep_rows = dataset[column].notna()
        if low_value is not None:
            keep_rows = keep_rows & (dataset[column] >= low_value)
        if high_value is not None:
            keep_rows = keep_rows & (dataset[column] <= high_value)
        filtered_datasets.append(dataset[keep_rows])

    return filtered_datasets

def get_bound(msg_to_user, column):
    """Gets bounds for the filter
        This function handles getting filtering bounds, validating them, and formatting them for use in the filter
        
        Args:
            msg_to_user (String): the message that needs to be displayed to inform the user of what to enter
            column (String): the column that is being sorted by 
            
        Returns:
            filter_boundary (Timestamp, None or Float): returns the formatted boundary for filtering based on user inputs 
    """
    filter_boundary = None
    keep_asking = True
    while keep_asking:
        user_boundary_input = input(msg_to_user).strip()
        
        if user_boundary_input == "":
            keep_asking = False
        
        else:
            if column == "Date":
                filter_boundary = pd.to_datetime(user_boundary_input, format="%Y-%m-%d", errors="coerce")
            else:
                filter_boundary = pd.to_numeric(user_boundary_input, errors="coerce")

            if pd.isna(filter_boundary):
                print("Invalid entry, please try again.")
                filter_boundary = None
            else:
                keep_asking = False
    return filter_boundary

def analysis_builder(datasets):
    """Calculates important metrics for the given datasets
        This function takes the selected datasets and performs min, max, mean calculations before outputting a table with that information
        
        Args:
            datasets (list): the list of dataframes selected for analysis 
            
        
        Returns:
            analyzed_datasets (list): a list of dataframes that hold the key metrics for each dataset analysis was performed on 
    """

    analyzed_datasets = []
    for dataset in datasets:
        # excludes blank datasets
        if len(dataset) == 0:
            analyzed_datasets.append(None)
        else:
            # Calculated key values then stacks them together into a dataframe 
            subset = dataset[["Price", "Alberta_Power_Demand"]].to_numpy()
            min_values = np.min(subset, axis=0)
            max_values = np.max(subset, axis=0)
            mean_values = np.mean(subset, axis=0)
            dataframe = np.vstack((min_values, max_values, mean_values))
            stats_table = pd.DataFrame(dataframe, index=["Min", "Max", "Mean"], columns=["Price ($)", "Demand (MW)"])
            analyzed_datasets.append(stats_table)

    return analyzed_datasets

def dataset_selector(working_datasets, filtered_datasets, action):
    """ Selects between the original data and filtered data
        This function allows the user to choose between their filtered and unfiltered data while also build a list of labels to go with the dataframes
        
        Args:
            working_datasets (list): the list of original imported dataframes
            filtered_datasets (list): the list of filtered dataframes created by the user
            action (string): a string that will tell the user what they are selecting the data for
        
        Returns:
            chosen_datasets (list): the list of selected dataframes
            chosen_labels (list): the list of selected dataframe labels 
    """
    # start by loading the working dataset labels to the list
    full_labels = []
    for i in range(len(working_datasets)):
        full_labels.append(f"Dataset {i + 1} (Unfiltered)")

    # Set defaults so code doesn't break 
    chosen_datasets = working_datasets
    chosen_labels = full_labels

    # Checks for filtered data then provides the option to include or exclude it
    if len(filtered_datasets) > 0:
        filtered_labels = []
        for i in range(len(filtered_datasets)):
            filtered_labels.append(f"Dataset {i + 1} (Filtered)")

        choosing = True
        while choosing:
            print(f"You have both filtered and unfiltered data. Which would you like to {action}?")
            print("1. Unfiltered data\n2. Filtered data\n3. Both")
            selection = input("Enter 1-3: ").strip()

            if selection == "1":
                choosing = False
            elif selection == "2":
                chosen_datasets = filtered_datasets
                chosen_labels = filtered_labels
                choosing = False
            elif selection == "3":
                chosen_datasets = working_datasets + filtered_datasets
                chosen_labels = full_labels + filtered_labels
                choosing = False
            else:
                print("Invalid choice, please enter 1-3")

    return chosen_datasets, chosen_labels

def plot_grid_data(datasets, labels, export):
    """Plots the selected data and exports the graphs
        This function uses the selected datasets and the labels to graph two preset subplots 
        
        Args:
            datasets (list): A list of dataframes that the user wants plotted 
            labels (list): A list of labels that correspond to the datasets chosen 
            export (bool): True if the user wants the graphs exported and False if the user does not
        
        Returns:
            None, the function only displays the plots and saves them
    """

    graph, axis = plt.subplots(1, 2, figsize = (15,10))
    ax_demand = axis[0]   
    ax_price = axis[1]   

    # Split each dataset by year so multi-year files are not averaged together
    series = []
    for dataset, label in zip(datasets, labels):
        for year, year_data in dataset.groupby(dataset["Date"].dt.year):
            series.append((f"{label} {year}", year_data))
    if len(series) == 0:
        print("No rows to graph.")
        plt.close(graph)
        return
    bar_width = 0.8 / len(series)

    # Grouping each dataset and formatting the way they are plotted based on if they were filtered
    for i, (label, dataset) in enumerate(series):
        # Graph will only compare average daily demand and monthly average price for simplicity
        demand_daily = dataset.groupby(dataset["Date"].dt.dayofyear)["Alberta_Power_Demand"].mean()
        price_monthly = dataset.groupby(dataset["Date"].dt.month)["Price"].mean()

        if "(Filtered)" in label:
            line_style = "--"
        else:
            line_style = "-"

        ax_demand.plot(demand_daily.index, demand_daily.values,
                       linestyle=line_style, marker=".", label=label)
        column_positioning = (i - (len(series) - 1) / 2) * bar_width
        ax_price.bar(price_monthly.index + column_positioning, price_monthly.values,
                     width=bar_width, label=label)

    # Formatting the two subplots
    ax_demand.set_title("Average daily Alberta demand")
    ax_demand.set_xlabel("Day")
    ax_demand.set_ylabel("Demand (MW)")
    ax_demand.legend()

    ax_price.set_title("Average monthly pool price")
    ax_price.set_xlabel("Month")
    ax_price.set_ylabel("Price ($/MWh)")
    ax_price.set_xticks(range(1, 13))
    ax_price.legend()

    plt.tight_layout()
    # This lets the function be reused by the export option by just changing the export parameter (less code to mess up)
    if export:
        file_name = input("Enter a file name for the graph (press Enter for grid_graph.png): ").strip()
        if file_name == "":
            file_name = "grid_graph.png"
        elif not file_name.endswith(".png"):
            file_name = file_name + ".png"
        plt.savefig(file_name, dpi=300, bbox_inches="tight")
        print(f"Graph saved as {file_name}")
    plt.show()

def export_csv(dataset, label):
    """Writes a dataFrame to a CSV
        This function turns a dataset into an exported CSV file using the label as the filename

    Args:
        dataset (dataFrame): the data to write
        label (str): the label for that dataset

    Returns:
        rows_written (int): the number of data rows written to the exported csv
        file_name (string): The name of the file that the dataset was exported to
    """
    file_name = label.replace(" ", "_").replace("(", "").replace(")", "") + ".csv"
    header = list(dataset.columns)

    # Changes all the data inside to dataframe to strings formatted accordingly and exports the CSV
    rows_written = 0
    with open(file_name, "w") as f:
        f.write(",".join(header) + "\n")
        for row in dataset.itertuples(index=False):
            values = []
            for value in row:
                if isinstance(value, pd.Timestamp):
                    values.append(value.strftime("%Y-%m-%d"))
                elif isinstance(value, float):
                    values.append(f"{value:.2f}")
                else:
                    values.append(str(value))
            f.write(",".join(values) + "\n")
            rows_written += 1
    return rows_written, file_name