# Healthcare Provider Search

An agentic search tool that finds nearby healthcare providers with commute times, ratings, and filtering capabilities. Built for hackathon demonstration.

## Features

- 🔍 **Provider Discovery**: Search for healthcare providers by service type (urgent care, primary care, dentist, etc.)
- 📍 **Location-Based**: Supports address text or lat/lng coordinates
- ⏱️ **Commute Calculation**: Real-time commute time and distance via routing API
- 🎯 **Smart Filtering**: Filter by reachability, open status, required services
- 📊 **Flexible Ranking**: Choose from best overall, closest, best rated, or customize soft constraints
- ✅ **Evidence-Backed**: All results include source links and verified data

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## Usage

1. **Select Service Type**: Choose the type of healthcare service (e.g., urgent care, dentist)

2. **Enter Location**: Provide your location as:
   - Address text: "NYU Courant, Manhattan"
   - Coordinates: "40.7128,-74.0060"

3. **Configure Search Parameters**:
   - Transport mode (driving, transit, walking)
   - Maximum commute time
   - Number of results
   - Open now filter

4. **Customize Soft Constraints** (Optional):
   - Adjust weights for rating, commute time, review volume
   - Weights are automatically normalized

5. **Click Search**: Results are ranked and displayed with:
   - Best overall recommendation
   - Detailed table with all providers
   - Expandable details for each provider

## System Architecture

```
app.py                    # Streamlit UI
├── agent/
│   ├── orchestrator.py   # Main workflow coordinator
│   ├── schemas.py        # Pydantic models
│   └── policy.py         # Rules and constraints
├── tools/
│   ├── search_provider.py
│   ├── geocoding.py
│   ├── routing.py
│   └── provider_details.py
├── pipeline/
│   ├── normalize.py
│   ├── validate.py
│   ├── rank.py
│   └── explain.py
└── integrations/
    ├── google_places.py
    ├── google_routes.py
    └── web_search.py
```

## Ranking Modes

- **Best Overall**: Balanced scoring (rating 55%, commute 25%, reviews 20%)
- **Closest**: Prioritizes shorter commute times
- **Best Rated**: Prioritizes higher ratings and review counts
- **Custom**: Adjust soft constraint weights manually

## Constraints

### Hard Constraints (Filtered)
- Commute time ≤ max_commute_minutes
- Open now (if requested and data available)
- Required services (if specified and confidently known)

### Soft Constraints (Ranked)
- Provider rating (0-5 stars)
- Commute time (shorter is better)
- Review volume (log scale, diminishing returns)
- Source trust (currently not used)


## Development

### Running Tests

```bash
pytest tests/
```

### Project Structure

- `config/settings.py`: Configuration and API keys
- `agent/`: Core logic and orchestration
- `tools/`: Individual tool implementations
- `pipeline/`: Data processing and ranking
- `integrations/`: External API clients

## Limitations (MVP)

- Limited to Google Places API (web search fallback not fully implemented)
- No caching (can be added for production)
- Single-page results (no pagination)
- Insurance filtering not implemented (data availability limited)

## Safety Notice

⚠️ **This tool does not provide medical advice or diagnose conditions. For medical emergencies, call 911 or visit an emergency room.**

## License

MIT
