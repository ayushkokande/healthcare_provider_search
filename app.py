# Streamlit UI / demo entrypoint

import streamlit as st
import asyncio
from agent.schemas import (
    SearchRequest, ServiceType, TransportMode, RankingMode, SoftConstraint
)
from agent.orchestrator import SearchOrchestrator


# Page config
st.set_page_config(
    page_title="Healthcare Provider Search",
    page_icon="🏥",
    layout="wide"
)

st.title("🏥 Healthcare Provider Search")
st.markdown("Find nearby healthcare providers with commute times and ratings")

# Initialize orchestrator
@st.cache_resource
def get_orchestrator():
    return SearchOrchestrator()


# Sidebar for inputs
with st.sidebar:
    st.header("Search Parameters")
    
    # Service type
    service_type = st.selectbox(
        "Service Type",
        options=list(ServiceType),
        format_func=lambda x: x.value.replace("_", " ").title()
    )
    
    # Location input
    location_input = st.text_input(
        "Location",
        placeholder="e.g., NYU Courant, Manhattan or 40.7128,-74.0060",
        help="Enter address, landmark, or lat/lng coordinates"
    )
    
    # Transport mode
    transport_mode = st.selectbox(
        "Transport Mode",
        options=list(TransportMode),
        format_func=lambda x: x.value.title()
    )
    
    # Max commute
    max_commute_minutes = st.slider(
        "Max Commute (minutes)",
        min_value=5,
        max_value=120,
        value=30,
        step=5
    )
    
    # Max results
    max_results = st.slider(
        "Max Results",
        min_value=3,
        max_value=20,
        value=5
    )
    
    # Open now
    open_now = st.checkbox("Open Now", value=True)
    
    # Optional fields
    st.subheader("Optional Filters")
    insurance = st.text_input("Insurance (optional)", placeholder="e.g., Aetna, UnitedHealth")
    required_services = st.text_input(
        "Required Services (comma-separated)",
        placeholder="e.g., x-ray, lab, wheelchair_accessible"
    )
    
    # Ranking mode
    ranking_mode = st.selectbox(
        "Ranking Mode",
        options=list(RankingMode),
        format_func=lambda x: x.value.replace("_", " ").title()
    )


# Main content area
st.header("Soft Constraints (Customize Ranking Weights)")
st.markdown("Adjust the importance of different factors in ranking. Weights will be normalized to sum to 1.0.")

col1, col2, col3, col4 = st.columns(4)

with col1:
    rating_weight = st.slider(
        "Rating Weight",
        min_value=0.0,
        max_value=1.0,
        value=0.55,
        step=0.05,
        help="Importance of provider rating (0-5 stars)"
    )

with col2:
    commute_weight = st.slider(
        "Commute Time Weight",
        min_value=0.0,
        max_value=1.0,
        value=0.25,
        step=0.05,
        help="Importance of shorter commute time"
    )

with col3:
    review_weight = st.slider(
        "Review Volume Weight",
        min_value=0.0,
        max_value=1.0,
        value=0.20,
        step=0.05,
        help="Importance of number of reviews"
    )

with col4:
    source_weight = st.slider(
        "Source Trust Weight",
        min_value=0.0,
        max_value=1.0,
        value=0.0,
        step=0.05,
        help="Importance of data source reliability (currently not used)"
    )

# Show current weight sum
total_weight = rating_weight + commute_weight + review_weight + source_weight
if total_weight > 0:
    weight_status = "✅ Normalized" if abs(total_weight - 1.0) < 0.01 else f"⚠️ Sum: {total_weight:.2f} (will be normalized)"
    st.caption(weight_status)

# Build soft constraints dict (only include non-zero weights)
soft_constraints = {}
if rating_weight > 0:
    soft_constraints[SoftConstraint.RATING] = rating_weight
if commute_weight > 0:
    soft_constraints[SoftConstraint.COMMUTE_TIME] = commute_weight
if review_weight > 0:
    soft_constraints[SoftConstraint.REVIEW_VOLUME] = review_weight
if source_weight > 0:
    soft_constraints[SoftConstraint.SOURCE_TRUST] = source_weight

# Parse required services
required_services_list = []
if required_services:
    required_services_list = [s.strip() for s in required_services.split(",") if s.strip()]

# Search button
search_button = st.button("🔍 Search Providers", type="primary", use_container_width=True)

# Results section
if search_button:
    if not location_input:
        st.error("Please enter a location to search")
    else:
        # Create search request
        request = SearchRequest(
            service_type=service_type,
            location_input=location_input,
            transport_mode=transport_mode,
            max_commute_minutes=max_commute_minutes,
            max_results=max_results,
            open_now=open_now,
            insurance=insurance if insurance else None,
            required_services=required_services_list if required_services_list else None,
            ranking_mode=ranking_mode,
            soft_constraints=soft_constraints if soft_constraints else None
        )
        
        # Show search in progress
        with st.spinner("Searching for providers..."):
            orchestrator = get_orchestrator()
            response = asyncio.run(orchestrator.search(request))
        
        # Display results
        if response.errors:
            for error in response.errors:
                st.error(f"⚠️ {error}")
        
        if response.results:
            st.success(f"Found {len(response.results)} reachable provider(s) in {response.execution_time_seconds:.1f}s")
            
            # Best Overall recommendation
            if response.results:
                best = response.results[0]
                st.subheader("🏆 Best Overall Recommendation")
                with st.container():
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        st.markdown(f"### {best.provider.name}")
                        if best.provider.address:
                            st.markdown(f"📍 {best.provider.address}")
                        if best.explanation:
                            st.markdown(f"💡 {best.explanation}")
                    with col2:
                        if best.provider.rating:
                            st.metric("Rating", f"{best.provider.rating:.1f} ⭐")
                        if best.route and best.route.duration_seconds:
                            commute_mins = best.route.duration_seconds / 60
                            st.metric("Commute", f"{commute_mins:.0f} min")
                
                # Action buttons
                button_cols = st.columns(4)
                if best.provider.source_url:
                    button_cols[0].markdown(f"[🗺️ View on Maps]({best.provider.source_url})")
                if best.provider.phone:
                    button_cols[1].markdown(f"📞 {best.provider.phone}")
                if best.provider.website:
                    button_cols[2].markdown(f"[🌐 Website]({best.provider.website})")
            
            # All results table
            st.subheader("📋 All Results")
            
            results_data = []
            for i, result in enumerate(response.results, 1):
                commute_str = "N/A"
                distance_str = "N/A"
                if result.route:
                    if result.route.duration_seconds:
                        commute_str = f"{result.route.duration_seconds / 60:.0f} min"
                    if result.route.distance_meters:
                        distance_str = f"{result.route.distance_meters / 1000:.1f} km"
                
                rating_str = f"{result.provider.rating:.1f}" if result.provider.rating else "N/A"
                reviews_str = str(result.provider.review_count) if result.provider.review_count else "N/A"
                open_status = "✅" if result.provider.open_now else "❌" if result.provider.open_now is False else "❓"
                score_str = f"{result.score:.3f}" if result.score else "N/A"
                
                results_data.append({
                    "#": i,
                    "Name": result.provider.name,
                    "Rating": rating_str,
                    "Reviews": reviews_str,
                    "Commute": commute_str,
                    "Distance": distance_str,
                    "Open": open_status,
                    "Score": score_str,
                    "Link": result.provider.source_url or ""
                })
            
            import pandas as pd
            df = pd.DataFrame(results_data)
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Link": st.column_config.LinkColumn("Link", display_text="View on Maps")
                }
            )
            
            # Detailed view in expanders
            st.subheader("🔍 Detailed Information")
            for i, result in enumerate(response.results, 1):
                with st.expander(f"{i}. {result.provider.name}"):
                    details_cols = st.columns(2)
                    with details_cols[0]:
                        st.markdown("**Provider Details**")
                        if result.provider.address:
                            st.write(f"📍 Address: {result.provider.address}")
                        if result.provider.phone:
                            st.write(f"📞 Phone: {result.provider.phone}")
                        if result.provider.website:
                            st.write(f"🌐 Website: {result.provider.website}")
                        if result.provider.services_tags:
                            st.write(f"🏷️ Services: {', '.join(result.provider.services_tags[:5])}")
                    
                    with details_cols[1]:
                        st.markdown("**Routing & Scoring**")
                        if result.route:
                            if result.route.duration_seconds:
                                st.write(f"⏱️ Duration: {result.route.duration_seconds / 60:.1f} minutes")
                            if result.route.distance_meters:
                                st.write(f"📏 Distance: {result.route.distance_meters / 1000:.2f} km")
                            st.write(f"🚗 Mode: {result.route.mode.value}")
                        st.write(f"✅ Reachable: {'Yes' if result.reachable else 'No'}")
                        if result.score:
                            st.write(f"📊 Score: {result.score:.3f}")
                        if result.explanation:
                            st.write(f"💡 {result.explanation}")
                    
                    if result.failures:
                        st.warning(f"⚠️ Constraints not met: {', '.join(result.failures)}")
            
            # Unreachable providers (if shown)
            if response.unreachable:
                st.subheader("⚠️ Unreachable Providers (Exceed Time Limit)")
                for result in response.unreachable:
                    with st.expander(f"{result.provider.name} - Not Reachable"):
                        st.write(f"Reason: {', '.join(result.failures)}")
                        if result.route and result.route.duration_seconds:
                            commute_mins = result.route.duration_seconds / 60
                            st.write(f"Commute time: {commute_mins:.1f} minutes (exceeds {max_commute_minutes} min limit)")
        else:
            st.warning("No reachable providers found. Try adjusting your search parameters.")

# Footer
st.markdown("---")
st.caption("⚠️ This tool does not provide medical advice. For emergencies, call 911 or visit an emergency room.")
