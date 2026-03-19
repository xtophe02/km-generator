"""Streamlit UI components module."""
import streamlit as st
import pandas as pd
from typing import Optional, Tuple, List, Dict
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class UIComponents:
    @staticmethod
    def office_address_selector(addresses: List[Tuple[str, str]]) -> Optional[str]:
        """Render office address selector."""
        # Store the selected address in session state
        if 'selected_office_address' not in st.session_state:
            st.session_state.selected_office_address = None
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            address_options = ["New Address..."] + [f"{name} ({addr})" for name, addr in addresses]
            selected = st.selectbox(
                "Select Office Address",
                options=address_options,
                help="Choose a saved office address or create a new one"
            )
        
        if selected == "New Address...":
            with st.form("new_address_form"):
                name = st.text_input("Office Name")
                address = st.text_input("Office Address")
                save_address = st.checkbox("Save this address for future use", value=False)
                submitted = st.form_submit_button("Use Address")
                
                if submitted:
                    if not address:
                        st.error("Please enter an address")
                        return None
                    
                    if save_address and name:
                        # Save if checkbox is checked and name is provided
                        st.session_state.managers['office'].save_address(name, address)
                        st.success(f"Address saved as '{name}'")
                    
                    # Store the address in session state
                    st.session_state.selected_office_address = address
                    return address
                
                # Return the stored address if it exists
                return st.session_state.selected_office_address
        else:
            # Extract and store the address from the selection
            address = selected.split("(")[1][:-1]
            st.session_state.selected_office_address = address
            return address
    
    @staticmethod
    def new_address_form() -> Optional[str]:
        """Render new address form."""
        with st.form("new_address_form"):
            name = st.text_input("Office Name")
            address = st.text_input("Office Address")
            submitted = st.form_submit_button("Save Address")
            
            if submitted and name and address:
                return address
        return None
    
    @staticmethod
    def file_uploader(key: str, help_text: str) -> Optional[object]:
        """Render file uploader."""
        return st.file_uploader(
            "Upload Data File",
            type=['xlsx', 'csv', 'json'],
            help=help_text,
            key=key
        )
    
    @staticmethod
    def show_trip_summary(trips: List[Dict]) -> None:
        """Show summary of generated trips."""
        try:
            # Debug the input
            logger.debug(f"Showing summary for {len(trips)} trips")
            
            # Create DataFrame from trips
            df = pd.DataFrame([
                {
                    'Date': trip['date'],
                    'Sites Visited': len(trip['sites']),
                    'Total Distance': f"{trip['total_distance']:.1f} km"
                }
                for trip in trips
            ])
            
            # Show summary stats
            total_distance = sum(trip['total_distance'] for trip in trips)
            total_sites = sum(len(trip['sites']) for trip in trips)
            
            st.write("### Trip Summary")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Days", len(trips))
            with col2:
                st.metric("Total Sites", total_sites)
            with col3:
                st.metric("Total Distance", f"{total_distance:.1f} km")
            
            # Show detailed table
            st.write("### Daily Breakdown")
            st.dataframe(
                df.style.format({
                    'Date': lambda x: pd.to_datetime(x).strftime('%Y-%m-%d')
                })
            )
            
        except Exception as e:
            logger.error(f"Error showing trip summary: {e}", exc_info=True)
            st.error("Error displaying trip summary")
            # Re-raise to handle in calling code
            raise
    
    @staticmethod
    def show_api_usage(counts: Dict):
        """Display API usage statistics."""
        st.sidebar.write("### API Usage")
        st.sidebar.write(f"Since: {counts['since']}")

        # Show quota exceeded warning if applicable
        if counts.get('google_quota_exceeded', False):
            st.sidebar.error("Google Maps API quota exceeded! Distance calculations may be inaccurate.")

        st.sidebar.write("#### API Calls")
        st.sidebar.write(f"Google Maps: {counts['google_maps']}")
        st.sidebar.write(f"OpenAI: {counts['openai']}")

        st.sidebar.write("#### Distance Cache")
        st.sidebar.write(f"Memory Cache Hits: {counts['memory_cache_hits']}")
        st.sidebar.write(f"Database Cache Hits: {counts['db_cache_hits']}")
        st.sidebar.write(f"Cache Misses: {counts['cache_misses']}")
        st.sidebar.write(f"Cache Hit Rate: {counts['cache_hit_rate']}") 