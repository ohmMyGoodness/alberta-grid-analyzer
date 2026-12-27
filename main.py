import analyzer_functions as a_fun
import os
 

def main():
    working_datasets = []
    filtered_datasets = []
    saved_graph_parameters = []
    analyzer_loop = True
    while analyzer_loop == True:
        user_input = a_fun.menu_loader()
    
        if user_input == 1:
            # This branch acts as the dataset loader/validator. 
            loading_datasets = True
            while loading_datasets:
                imported_csv = str(input("Please input the exact name of the CSV file you would like to import (must be in the same folder as this program, or press Enter to return to the menu): ").strip())
                validation = a_fun.filename_validator(imported_csv)
                if imported_csv == "":
                    loading_datasets = False
                elif validation:
                    try:
                        clean_dataset = a_fun.load_data(imported_csv)
                    except (ValueError, AttributeError):
                        print("That file is not in the AESO Historical Pool Price format. Please try again.")
                        continue
                    working_datasets.append(clean_dataset)
                    filtered_datasets = []  # old filter results don't include the new dataset
                    print('Dataset successfully loaded!')
                    second_dataset = str(input("Would you like to load another data set? (Y/N)\n").lower().strip())
                    if second_dataset.lower() != "y":
                        loading_datasets = False
                        continue
                else:
                    print("File not found, or not a .csv file. Please check the name and try again.")

        elif user_input == 2: # Read dataset
            if len(working_datasets) >= 1:
                for i, dataset in enumerate(working_datasets):
                    print(f" Dataset {i + 1}")
                    print(dataset.head())
            else:
                print("Please load a dataset. (Option 1)")

        elif user_input == 3:# Filter Data

            # This block prints the filter selection menu and takes an input
            if len(working_datasets) == 0:
                print("Please load a dataset. (Option 1)")
                continue

            filter_choice = 0
            filter_columns = {1: "Price", 2: "Date", 3: "Hour_Beginning", 4: "Alberta_Power_Demand"}
            filter_selection = True
            getting_bounds = False

            # Filter selection loop
            while filter_selection:
                print("Filter:\n1. By Price\n2. By Date\n3. By Hour\n4. By Demand")
                filter_choice = input("Enter 1-4: ").strip()
                if filter_choice.isdigit() and (int(filter_choice) in filter_columns.keys()):
                    filter_choice = int(filter_choice)
                    filter_selection = False
                    getting_bounds = True
                else:
                    print("Invalid Choice, please enter 1-4")

            while getting_bounds:
                column = filter_columns[filter_choice] # type: ignore
                if column == "Date":
                    print("Enter dates as YYYY-MM-DD")
                low_value = a_fun.get_bound("Lower bound (blank for none): ", column)
                high_value = a_fun.get_bound("Upper bound (blank for none): ", column)

                if low_value is None and high_value is None:
                    # No bounds at all would just return the full dataset
                    print("Please enter at least one bound.")
                else:
                    # Swap the bounds if they were entered in the wrong order
                    if low_value is not None and high_value is not None and (high_value < low_value): # type: ignore
                        low_value, high_value = high_value, low_value
                        print("Bounds were out of order, so they were swapped.")

                    filtered_datasets = a_fun.data_filter(low_value, high_value, column, working_datasets)
                    getting_bounds = False

        elif user_input == 4:  # Calculate metrics
            # check dataset is loaded before graphing
            if len(working_datasets) == 0:
                print("Please load a dataset. (Option 1)")
                continue


            analysis_datasets, analysis_labels = a_fun.dataset_selector(working_datasets, filtered_datasets, "analyze")

            # perform the analysis
            analyzed_datasets = a_fun.analysis_builder(analysis_datasets)

            # print the analysis with labels for clarity
            for i, stats_table in enumerate(analyzed_datasets):
                print(f"\n{analysis_labels[i]}:")
                if stats_table is None:
                    print("No rows to analyze.")
                else:
                    print(stats_table.round(2))

        elif user_input == 5:  # Graph data
            # check dataset is loaded before graphing
            if len(working_datasets) == 0:
                print("Please load a dataset. (Option 1)")
                continue

            # Ask which data to graph and get matching labels
            graph_datasets, graph_labels = a_fun.dataset_selector(working_datasets, filtered_datasets, "visualize")

            # save the info for making the graph so they can be exported later
            saved_graph_parameters = [graph_datasets, graph_labels]

            a_fun.plot_grid_data(graph_datasets, graph_labels, export=False)

        elif user_input == 6:  # Export data and graphs
            # Make sure a dataset is loaded before exporting
            if len(working_datasets) == 0:
                print("Please load a dataset. (Option 1)")
                continue

            # This calls the dataset selector function and then uses the exporter function to save the data
            export_datasets, export_labels = a_fun.dataset_selector(working_datasets, filtered_datasets, "export")
            for i, dataset in enumerate(export_datasets): # type: ignore
                successful_output_rows, file_name = a_fun.export_csv(dataset, export_labels[i])
                print(f"{export_labels[i]}: {successful_output_rows} rows saved as {file_name}")

            # Offer to export the last graph, if one has been made
            if len(saved_graph_parameters) > 0:
                print("You have a saved graph. Would you like to export it?")
                graph_input_loop = True
                while graph_input_loop:
                    graph_user_input = input("Y/N: ").strip().lower()
                    if graph_user_input == "y":
                        a_fun.plot_grid_data(saved_graph_parameters[0], saved_graph_parameters[1], export=True)
                        graph_input_loop = False
                    elif graph_user_input == "n":
                        print("Graph will not be exported.")
                        graph_input_loop = False
                    else:
                        print("Invalid choice, please enter Y or N")
            

        elif user_input == 7: # Exit the program
            print("Thank you for your time. Program now closing")
            analyzer_loop = False

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()

    
    
