import streamlit as st
import pandas as pd
from datetime import datetime
import logging
import logging.config
import os
from dotenv import load_dotenv
import zipfile
from io import BytesIO

# Import from local modules using absolute imports
from config import LOGGING_CONFIG, DATABASE_PATH
from utils.db_operations import DatabaseManager, CodeSitesManager, OfficeAddressManager, TripManager
from utils.data_validator import DataValidator
from utils.streamlit_ui import UIComponents
from utils.generator import TripGenerator
from utils.report import KMReportGenerator
from utils.api_tracker import APITracker
from utils.file_handler import FileHandler

# Configure logging
logging.config.dictConfig(LOGGING_CONFIG)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()
OPENAI_MODEL = os.getenv("OPENAI_MODEL")

# Configure page
st.set_page_config(page_title="KM Report Generator", layout="wide")

# Initialize API tracker first
if 'api_tracker' not in st.session_state:
    st.session_state.api_tracker = APITracker()

# Initialize validator
if 'validator' not in st.session_state:
    st.session_state.validator = DataValidator(OPENAI_MODEL, st.session_state.api_tracker)

# Initialize managers
if 'managers' not in st.session_state:
    db_manager = DatabaseManager(DATABASE_PATH)
    st.session_state.managers = {
        'db': db_manager,
        'code_sites': CodeSitesManager(db_manager),
        'office': OfficeAddressManager(db_manager),
        'trips': TripManager(db_manager)
    }

# Show API usage
UIComponents.show_api_usage(st.session_state.api_tracker.get_counts())

# Sidebar navigation
page = st.sidebar.radio("Choose Input Method", ["Manual Input", "Batch Input", "Code Sites Management"])

# Page handlers
if page == "Manual Input":
    st.title("KM Report - Manual Input")
    
    # Get office address
    addresses = st.session_state.managers['office'].get_addresses()
    office_address = UIComponents.office_address_selector(addresses)
    
    if not office_address:
        st.error("Please select or enter an office address")
        st.stop()
    
    # Get available tables
    available_tables = st.session_state.managers['code_sites'].get_tables()
    if not available_tables:
        st.error("No code site tables found. Please create a table first.")
        st.stop()
    
    # Create two columns - one for form, one for results
    col1, col2 = st.columns([1, 2])
    
    with col1:
        with st.form("km_report_form"):
            # Form inputs
            consultant_name = st.text_input("Consultant Name*")
            report_month = st.date_input(
                "Select Month",
                value=datetime.now().replace(day=1),
                help="Select the month for trip generation"
            )
            kilometers = st.number_input(
                "Total Kilometers*",
                min_value=0.0,
                format="%.1f"
            )
            selected_table = st.selectbox(
                "Select Code Sites Table",
                options=available_tables,
                help="Choose the table containing code sites"
            )
            
            submit_button = st.form_submit_button("Generate Report")
    
    # Handle form submission
    if submit_button:
        with col2:
            if not consultant_name:
                st.error("Please enter Consultant Name")
            elif kilometers <= 0:
                st.error("Please enter valid Total Kilometers")
            else:
                try:
                    # Debug point 1
                    # st.write("Debug: Starting trip generation")
                    # st.write(f"Debug: report_month type: {type(report_month)}, value: {report_month}")
                    
                    # Generate trips
                    generator = TripGenerator(
                        office_address=office_address,
                        target_kilometers=kilometers,
                        table_name=selected_table
                    )
                    
                    with st.spinner("Generating trips..."):
                        trips = generator.generate_trips(start_date=report_month)
                    
                    # Debug point 2
                    # st.write(f"Debug: Generated trips count: {len(trips)}")
                    # st.write(f"Debug: First trip: {trips[0]}")
                    
                    if trips:
                        # Show trip summary
                        # Debug point 3
                        # st.write("Debug: About to show trip summary")
                        UIComponents.show_trip_summary(trips)
                        
                        # Debug point 4
                        # st.write("Debug: Trip summary shown, generating PDF")
                        
                        # Generate PDF
                        report_generator = KMReportGenerator()
                        pdf_bytes = report_generator.generate_report(
                            consultant_name=consultant_name,
                            report_date=report_month,
                            trips=trips
                        )
                        
                        # Debug point 5
                        # st.write("Debug: PDF generated")
                        
                        # Save trips
                        st.session_state.managers['trips'].save_trips({
                            'consultant_name': consultant_name,
                            'report_month': report_month.strftime('%Y-%m'),
                            'target_kilometers': kilometers,
                            'trips_data': trips,
                            'office_address': office_address
                        })
                        
                        # Download button
                        total_distance = sum(t['total_distance'] for t in trips)
                        filename = (
                            f"{consultant_name.replace(' ', '_')}_"
                            f"{total_distance:.1f}_KM_"
                            f"{report_month.strftime('%m%Y')}.pdf"
                        )
                        
                        st.download_button(
                            "Download PDF Report",
                            pdf_bytes,
                            filename,
                            "application/pdf",
                            key='download-pdf'
                        )
                    else:
                        st.warning("No trips could be generated.")
                        
                except Exception as e:
                    st.error(f"Error generating report: {str(e)}")
                    logger.error(f"Report generation error: {str(e)}", exc_info=True)

elif page == "Batch Input":
    st.title("KM Report - Batch Input")
    
    # 1. Get office address
    addresses = st.session_state.managers['office'].get_addresses()
    office_address = UIComponents.office_address_selector(addresses)
    
    if not office_address:
        st.error("Please select or enter an office address")
        st.stop()
    
    # 2. Get available tables
    available_tables = st.session_state.managers['code_sites'].get_tables()
    if not available_tables:
        st.error("No code site tables found. Please create a table first.")
        st.stop()
    
    # Select table
    selected_table = st.selectbox(
        "Select Code Sites Table",
        options=available_tables,
        help="Choose the table containing code sites"
    )
    
    # 3. File upload and OpenAI validation
    uploaded_file = UIComponents.file_uploader(
        key="batch_upload",
        help_text="Upload file containing consultant names, effective dates, and total kilometers"
    )
    
    if uploaded_file:
        try:
            # Create a unique key for this file to detect changes
            file_key = f"{uploaded_file.name}_{uploaded_file.size}"

            # Read file
            if uploaded_file.name.endswith('.xlsx'):
                df = pd.read_excel(uploaded_file)
            elif uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_json(uploaded_file)

            # Show raw data
            st.write("### Raw Data")
            st.dataframe(df)

            # Only validate if file changed (avoid double validation on rerun)
            if st.session_state.get('batch_file_key') != file_key:
                # Map columns — detect known column names
                col_map = {}
                for col in df.columns:
                    cl = col.strip().lower()
                    if cl == 'worker':
                        col_map['name'] = col
                    elif cl in ('amount', 'mileage amount'):
                        col_map['km'] = col
                    elif cl == 'effective date':
                        col_map['date'] = col

                if 'name' not in col_map or 'km' not in col_map:
                    raise ValueError(
                        f"File must have 'Worker' and 'Amount'/'Mileage Amount' columns. "
                        f"Found: {list(df.columns)}"
                    )

                validated_data = []
                skipped = 0
                for _, row in df.iterrows():
                    name = str(row[col_map['name']]).strip()
                    try:
                        km = float(row[col_map['km']])
                    except (ValueError, TypeError):
                        skipped += 1
                        continue

                    # Basic validation
                    if not name or km <= 0 or km > 8000:
                        skipped += 1
                        continue

                    entry = {
                        'consultant_name': name,
                        'total_kilometers': round(km, 2),
                    }
                    if 'date' in col_map:
                        try:
                            entry['effective_date'] = str(pd.to_datetime(row[col_map['date']]))
                        except Exception:
                            pass
                    validated_data.append(entry)

                if not validated_data:
                    raise ValueError("No valid rows found (need name, km > 0 and <= 7000)")

                if skipped:
                    st.warning(f"Skipped {skipped} invalid rows (empty name, km <= 0 or > 7000)")

                # Store validated data and file key in session state
                st.session_state.validated_batch_data = validated_data
                st.session_state.batch_file_key = file_key
            else:
                # Use cached validated data
                validated_data = st.session_state.validated_batch_data

            # Show validated data
            st.success(f"Data validated: {len(validated_data)} records")
            st.write("### Validated Data")
            validated_df = pd.DataFrame(validated_data)
            st.dataframe(validated_df)
            
            # 5. Generate reports button
            if st.button("Generate Reports"):
                try:
                    with st.spinner("Generating reports..."):
                        successful = 0
                        failed = 0
                        pdf_files = []  # Store PDF data
                        
                        # Use stored validated data instead of validating again
                        shared_state = None  # Reuse distance cache across workers
                        for consultant in st.session_state.validated_batch_data:
                            try:
                                # Determine the effective date for this consultant
                                if 'effective_date' in consultant and consultant['effective_date']:
                                    try:
                                        row_date = pd.to_datetime(consultant['effective_date']).to_pydatetime().replace(day=1)
                                    except Exception:
                                        row_date = datetime.now().replace(day=1)
                                else:
                                    row_date = datetime.now().replace(day=1)

                                st.write(f"### Processing {consultant['consultant_name']} — {row_date.strftime('%B %Y')}")

                                # Generate trips (reuse shared state to avoid reloading cache)
                                generator = TripGenerator(
                                    office_address=office_address,
                                    target_kilometers=consultant['total_kilometers'],
                                    table_name=selected_table,
                                    _shared_state=shared_state
                                )
                                if shared_state is None:
                                    shared_state = generator.get_shared_state()

                                trips = generator.generate_trips(start_date=row_date)

                                if trips:
                                    # Show trip summary
                                    UIComponents.show_trip_summary(trips)

                                    # Generate PDF
                                    report_generator = KMReportGenerator()
                                    pdf_bytes = report_generator.generate_report(
                                        consultant_name=consultant['consultant_name'],
                                        report_date=row_date,
                                        trips=trips
                                    )

                                    # Save trips
                                    st.session_state.managers['trips'].save_trips({
                                        'consultant_name': consultant['consultant_name'],
                                        'report_month': row_date.strftime('%Y-%m'),
                                        'target_kilometers': consultant['total_kilometers'],
                                        'trips_data': trips,
                                        'office_address': office_address
                                    })

                                    # Store PDF data
                                    filename = (
                                        f"{consultant['consultant_name'].replace(' ', '_')}_"
                                        f"{sum(t['total_distance'] for t in trips):.1f}_KM_"
                                        f"{row_date.strftime('%m%Y')}.pdf"
                                    )
                                    pdf_files.append((filename, pdf_bytes))
                                    successful += 1
                                else:
                                    failed += 1
                                    st.error(f"Failed to generate trips for {consultant['consultant_name']}")
                                    
                            except Exception as e:
                                logger.error(f"Error processing {consultant['consultant_name']}: {e}")
                                st.error(f"Error processing {consultant['consultant_name']}: {str(e)}")
                                failed += 1
                                continue
                        
                        # Create zip file with all PDFs
                        if pdf_files:
                            zip_buffer = BytesIO()
                            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
                                for filename, pdf_bytes in pdf_files:
                                    zip_file.writestr(filename, pdf_bytes)
                            
                            # Download button for zip
                            st.download_button(
                                "Download All PDF Reports",
                                zip_buffer.getvalue(),
                                f"km_reports_batch.zip",
                                "application/zip",
                                key='download-zip'
                            )
                        
                        # Show final summary
                        st.write("### Processing Summary")
                        st.write(f"Successfully processed: {successful} consultants")
                        if failed > 0:
                            st.warning(f"Failed to process: {failed} consultants")
                        
                except Exception as e:
                    st.error(f"Error generating reports: {str(e)}")
                    logger.error(f"Batch processing error: {str(e)}", exc_info=True)
                    
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
            logger.error(f"File processing error: {str(e)}", exc_info=True)

elif page == "Code Sites Management":
    st.title("Code Sites Management")

    # Create tabs for different operations
    tab1, tab2, tab3 = st.tabs(["Create New Dataset", "Manage Existing Datasets", "Database Cleanup"])
    
    with tab1:
        st.header("Create New Dataset")
        
        # Get dataset name
        dataset_name = st.text_input(
            "Dataset Name*",
            help="Enter a unique name for the new dataset. Only letters, numbers, and underscores allowed."
        )
        
        # File upload
        uploaded_file = UIComponents.file_uploader(
            key="new_dataset_upload",
            help_text="Upload file containing code sites data (code and address fields required)"
        )
        
        if st.button("Create Dataset", disabled=not (dataset_name and uploaded_file)):
            try:
                # Validate and clean dataset name
                safe_name = dataset_name.strip().replace(' ', '_')
                if not safe_name.replace('_', '').isalnum():
                    raise ValueError("Dataset name can only contain letters, numbers, and underscores")
                
                # Check if table exists
                if safe_name in st.session_state.managers['code_sites'].get_tables():
                    raise ValueError(f"Dataset '{safe_name}' already exists")
                
                # Read data
                data = FileHandler.read_data_file(uploaded_file)
                
                # Validate with OpenAI
                with st.spinner("Validating data with OpenAI..."):
                    validated_data = st.session_state.validator.validate_code_sites(data)
                    
                    if not validated_data:
                        raise ValueError("No valid data after validation")
                    
                    # Create table with validated data
                    st.session_state.managers['code_sites'].create_table(safe_name, validated_data)
                
                st.success(f"Dataset '{safe_name}' created successfully!")
                
                # Show preview
                st.write("### Preview")
                st.dataframe(pd.DataFrame(validated_data))
                
            except Exception as e:
                st.error(f"Error processing dataset: {str(e)}")
                logger.error(f"Dataset creation error: {str(e)}", exc_info=True)

    with tab2:
        st.header("Manage Existing Datasets")
        
        # Get available tables
        available_tables = st.session_state.managers['code_sites'].get_tables()
        if not available_tables:
            st.info("No datasets found. Create a new dataset in the 'Create New Dataset' tab.")
            st.stop()
        
        # Select dataset to manage
        selected_table = st.selectbox(
            "Select Dataset",
            options=available_tables,
            help="Choose a dataset to manage"
        )
        
        if selected_table:
            # Show current data
            sites = st.session_state.managers['code_sites'].get_sites(selected_table)
            if sites:
                st.write("### Current Data")
                st.dataframe(pd.DataFrame(sites))
                st.write(f"Total entries: {len(sites)}")
            
            # Management options
            action = st.radio(
                "Choose Action",
                ["Append Data", "Replace Data", "Delete Dataset"]
            )
            
            if action in ["Append Data", "Replace Data"]:
                uploaded_file = UIComponents.file_uploader(
                    key="manage_dataset_upload",
                    help_text="Upload file containing code sites data"
                )
                
                if uploaded_file and st.button(f"Confirm {action}"):
                    try:
                        with st.spinner("Processing data..."):
                            # Read file
                            filename = uploaded_file.name.lower()
                            if filename.endswith('.xlsx'):
                                df = pd.read_excel(uploaded_file)
                            elif filename.endswith('.csv'):
                                df = pd.read_csv(uploaded_file)
                            elif filename.endswith('.json'):
                                df = pd.read_json(uploaded_file)
                            else:
                                st.error("Unsupported file format")
                                st.stop()
                            
                            # Validate data
                            validated_data = st.session_state.validator.validate_code_sites(df.to_dict('records'))
                            
                            if action == "Append Data":
                                st.session_state.managers['code_sites'].insert_data(selected_table, validated_data)
                                msg = "appended to"
                            else:  # Replace Data
                                st.session_state.managers['code_sites'].replace_data(selected_table, validated_data)
                                msg = "replaced in"
                            
                        st.success(f"Data successfully {msg} '{selected_table}'!")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Error processing data: {str(e)}")
                        logger.error(f"Data processing error: {str(e)}", exc_info=True)
            
            elif action == "Delete Dataset" and st.button("Confirm Delete", type="primary"):
                try:
                    st.session_state.managers['code_sites'].delete_table(selected_table)
                    st.success(f"Dataset '{selected_table}' deleted successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error deleting dataset: {str(e)}")
                    logger.error(f"Dataset deletion error: {str(e)}", exc_info=True)

    with tab3:
        st.header("Database Cleanup")
        st.write("Use these tools to clean up cached data and free up space.")

        # Get database stats
        try:
            with st.session_state.managers['db'].get_connection() as conn:
                cursor = conn.cursor()

                # Count cached distances
                cursor.execute("SELECT COUNT(*) FROM distances")
                distance_count = cursor.fetchone()[0]

                # Count trips
                cursor.execute("SELECT COUNT(*) FROM trips")
                trips_count = cursor.fetchone()[0]

                # Get all code sites tables and their counts
                tables = st.session_state.managers['code_sites'].get_tables()
                table_counts = {}
                for table in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    table_counts[table] = cursor.fetchone()[0]

            # Display stats
            st.write("### Database Statistics")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Cached Distances", distance_count)
            with col2:
                st.metric("Saved Trips", trips_count)
            with col3:
                st.metric("Code Site Tables", len(tables))

            if table_counts:
                st.write("### Code Sites per Table")
                for table, count in table_counts.items():
                    st.write(f"- **{table}**: {count} sites")

            st.divider()

            # Cleanup options
            st.write("### Cleanup Options")

            # Clear distance cache
            st.write("#### Clear Distance Cache")
            st.write("This will delete all cached distances. They will be recalculated when needed.")
            if st.button("Clear Distance Cache", type="secondary"):
                try:
                    st.session_state.managers['db'].execute_query("DELETE FROM distances")
                    st.success(f"Cleared {distance_count} cached distances!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error clearing cache: {str(e)}")

            # Clear trips history
            st.write("#### Clear Trips History")
            st.write("This will delete all saved trip records.")
            if st.button("Clear Trips History", type="secondary"):
                try:
                    st.session_state.managers['db'].execute_query("DELETE FROM trips")
                    st.success(f"Cleared {trips_count} trip records!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error clearing trips: {str(e)}")

            # Delete all code sites tables
            st.write("#### Delete All Code Sites Tables")
            st.warning("This will delete ALL code sites tables. This action cannot be undone!")
            if st.button("Delete All Code Sites Tables", type="primary"):
                try:
                    for table in tables:
                        st.session_state.managers['db'].execute_query(f"DROP TABLE IF EXISTS {table}")
                    st.success(f"Deleted {len(tables)} code sites tables!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error deleting tables: {str(e)}")

            # Vacuum database
            st.divider()
            st.write("#### Optimize Database")
            st.write("Run VACUUM to reclaim disk space after deleting data.")
            if st.button("Optimize Database"):
                try:
                    with st.session_state.managers['db'].get_connection() as conn:
                        conn.execute("VACUUM")
                    st.success("Database optimized!")
                except Exception as e:
                    st.error(f"Error optimizing database: {str(e)}")

        except Exception as e:
            st.error(f"Error loading database stats: {str(e)}")
            logger.error(f"Database stats error: {str(e)}", exc_info=True) 