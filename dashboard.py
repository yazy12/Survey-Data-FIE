import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

# Set page config
st.set_page_config(
    page_title="Staff Concerns Dashboard", 
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .metric-card {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #FF6B6B;
        margin-bottom: 10px;
    }
    .big-number {
        font-size: 42px;
        font-weight: bold;
        color: #1f2937;
    }
    .sub-text {
        color: #6b7280;
        font-size: 14px;
    }
    </style>
""", unsafe_allow_html=True)

# Load data
@st.cache_data
def load_data():
    df = pd.read_csv('Survey Data  - CSS Responses Classified.csv')
    return df

df = load_data()

# Calculate totals
total_responses = df['occurrence_count'].sum()
total_categories = len(df)
top_concern = df.iloc[df['occurrence_count'].idxmax()]

# ========== SIDEBAR ==========
with st.sidebar:
    st.title("Staff Concerns")
    st.markdown("---")
    
    # Filters
    st.subheader("Filters")
    
    # Category filter
    categories = ['All'] + df['primary concern'].tolist()
    selected_category = st.selectbox("Select Concern Category", categories)
    
    # Threshold filter
    min_mentions = st.slider(
        "Minimum Mentions", 
        min_value=0, 
        max_value=int(df['occurrence_count'].max()),
        value=50
    )
    
    # Sorting preference
    sort_by = st.radio(
        "Sort By",
        ['Most Mentions', 'Least Mentions', 'Alphabetical']
    )
    
    st.markdown("---")
    st.info(f"📊 **Total Concerns:** {total_responses:,}")
    st.info(f"📌 **Categories:** {total_categories}")
    

# Apply filters
filtered_df = df.copy()
if selected_category != 'All':
    filtered_df = filtered_df[filtered_df['primary concern'] == selected_category]
filtered_df = filtered_df[filtered_df['occurrence_count'] >= min_mentions]

# Apply sorting
if sort_by == 'Most Mentions':
    filtered_df = filtered_df.sort_values('occurrence_count', ascending=False)
elif sort_by == 'Least Mentions':
    filtered_df = filtered_df.sort_values('occurrence_count', ascending=True)
else:
    filtered_df = filtered_df.sort_values('primary concern')

# ========== MAIN DASHBOARD ==========
st.title("Staff Concerns Dashboard")
st.markdown("### Survey Data - CSS Responses Classified")
st.markdown("---")

# ========== TOP METRICS ROW ==========
col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.markdown(f"""
    <div class="metric-card">
        <div style="font-size:14px;color:#6b7280;">Total Responses</div>
        <div class="big-number">{total_responses:,}</div>
        <div class="sub-text">All staff survey responses</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div class="metric-card" style="border-left-color:#FFA94D;">
        <div style="font-size:14px;color:#6b7280;">Top Concern</div>
        <div style="font-size:24px;font-weight:bold;color:#1f2937;">{top_concern['primary concern']}</div>
        <div class="sub-text">{top_concern['occurrence_count']:,} mentions ({top_concern['occurrence_count']/total_responses*100:.1f}%)</div>
    </div>
    """, unsafe_allow_html=True)

with col3:
    active_concerns = filtered_df[filtered_df['primary concern'] != 'noComment']
    pct_with_concern = (active_concerns['occurrence_count'].sum() / total_responses) * 100
    st.markdown(f"""
    <div class="metric-card" style="border-left-color:#51CF66;">
        <div style="font-size:14px;color:#6b7280;">Staff with Concerns</div>
        <div class="big-number">{pct_with_concern:.0f}%</div>
        <div class="sub-text">Excluding "No Comment" responses</div>
    </div>
    """, unsafe_allow_html=True)

with col4:
    no_comment = df[df['primary concern'] == 'noComment']['occurrence_count'].values[0] if 'noComment' in df['primary concern'].values else 0
    st.markdown(f"""
    <div class="metric-card" style="border-left-color:#FFD93D;">
        <div style="font-size:14px;color:#6b7280;">No Comment</div>
        <div class="big-number">{no_comment:,}</div>
        <div class="sub-text">{(no_comment/total_responses)*100:.1f}% of responses</div>
    </div>
    """, unsafe_allow_html=True)

with col5:
    if len(filtered_df) > 0:
        avg_mentions = filtered_df['occurrence_count'].mean()
    else:
        avg_mentions = 0
    st.markdown(f"""
    <div class="metric-card" style="border-left-color:#A78BFA;">
        <div style="font-size:14px;color:#6b7280;">Avg. Mentions</div>
        <div class="big-number">{avg_mentions:.0f}</div>
        <div class="sub-text">Per concern category</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# ========== MAIN CHARTS ROW ==========
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📊 Concern Distribution")
    
    # Create bar chart with color coding
    colors = []
    for concern in filtered_df['primary concern']:
        if concern == 'payAndBenefits':
            colors.append('#FF6B6B')  # Red - financial
        elif concern in ['behaviorAndDiscipline', 'studentAndParentAccountability']:
            colors.append('#FF9F43')  # Orange - behavioral
        elif concern in ['transportation', 'schoolStartTimes', 'class Size', 'facilities']:
            colors.append('#FECA57')  # Yellow - logistics
        elif concern in ['staffing', 'professionalDevelopment']:
            colors.append('#54A0FF')  # Blue - HR/development
        elif concern in ['safetyConcerns']:
            colors.append('#FF6B6B')  # Red - safety
        elif concern in ['communication', 'curriculum']:
            colors.append('#5F27CD')  # Purple - academic/communication
        else:
            colors.append('#8395A7')  # Gray - other
    
    fig = px.bar(
        filtered_df, 
        x='occurrence_count', 
        y='primary concern',
        orientation='h',
        title=f"Staff Concerns by Category ({len(filtered_df)} categories shown)",
        labels={'occurrence_count': 'Number of Mentions', 'primary concern': 'Concern Category'},
        color='occurrence_count',
        color_continuous_scale='Reds',
        text='occurrence_count'
    )
    
    fig.update_traces(
        textposition='outside',
        texttemplate='%{text:,}',
        marker=dict(color=colors, line=dict(color='white', width=1))
    )
    
    fig.update_layout(
        height=600,
        showlegend=False,
        xaxis=dict(gridcolor='#f0f0f0'),
        yaxis=dict(gridcolor='#f0f0f0')
    )
    
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("🎯 Concern Distribution")
    
    # Create pie chart - show top categories
    top_categories = filtered_df.nlargest(8, 'occurrence_count')
    other_sum = filtered_df[~filtered_df['primary concern'].isin(top_categories['primary concern'])]['occurrence_count'].sum()
    
    if other_sum > 0:
        other_df = pd.DataFrame({'primary concern': ['Other'], 'occurrence_count': [other_sum]})
        pie_df = pd.concat([top_categories, other_df])
    else:
        pie_df = top_categories
    
    fig = px.pie(
        pie_df,
        values='occurrence_count',
        names='primary concern',
        title='Concern Distribution (Top Categories)',
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hoverinfo='label+value+percent'
    )
    
    fig.update_layout(height=450)
    st.plotly_chart(fig, use_container_width=True)
    
    # Show "No Comment" impact
    if 'noComment' in df['primary concern'].values:
        no_comment_count = df[df['primary concern'] == 'noComment']['occurrence_count'].values[0]
        st.info(f"💬 **{no_comment_count:,}** responses had 'No Comment' - representing {(no_comment_count/total_responses)*100:.1f}% of total")

st.markdown("---")

# ========== INSIGHTS AND TRENDS ==========
st.subheader("📈 Key Insights & Trends")

col1, col2, col3 = st.columns(3)

with col1:
    # Top 3 concerns
    top3 = filtered_df.nlargest(3, 'occurrence_count')
    st.markdown("**🔴 Top 3 Concerns**")
    for i, row in top3.iterrows():
        pct = (row['occurrence_count'] / total_responses) * 100
        st.markdown(f"""
        <div style="padding:8px; margin:4px 0; background-color:#FFF5F5; border-radius:5px; border-left:3px solid #FF6B6B;">
            <b>{row['primary concern']}</b><br>
            {row['occurrence_count']:,} mentions ({pct:.1f}% of total)
        </div>
        """, unsafe_allow_html=True)

with col2:
    # Bottom 3 concerns (excluding "other")
    bottom = filtered_df[filtered_df['primary concern'] != 'other'].nsmallest(3, 'occurrence_count')
    st.markdown("**🟢 Least Common Concerns**")
    for i, row in bottom.iterrows():
        pct = (row['occurrence_count'] / total_responses) * 100
        st.markdown(f"""
        <div style="padding:8px; margin:4px 0; background-color:#F0FFF4; border-radius:5px; border-left:3px solid #51CF66;">
            <b>{row['primary concern']}</b><br>
            {row['occurrence_count']:,} mentions ({pct:.1f}% of total)
        </div>
        """, unsafe_allow_html=True)

with col3:
    # Category breakdown
    categories = {
        '💰 Financial': ['payAndBenefits'],
        '👥 Behavioral': ['behaviorAndDiscipline', 'studentAndParentAccountability'],
        '🚗 Logistics': ['transportation', 'schoolStartTimes', 'class Size', 'facilities'],
        '👨‍🏫 HR/Staff': ['staffing', 'professionalDevelopment'],
        '🔒 Safety': ['safetyConcerns'],
        '📚 Academic': ['curriculum', 'communication']
    }
    
    category_totals = {}
    for cat, items in categories.items():
        total = df[df['primary concern'].isin(items)]['occurrence_count'].sum()
        category_totals[cat] = total
    
    st.markdown("**📂 Category Breakdown**")
    for cat, total in category_totals.items():
        pct = (total / total_responses) * 100
        st.progress(pct/100, text=f"{cat}: {pct:.1f}%")

st.markdown("---")

# ========== DETAILED DATA VIEW ==========
with st.expander("📋 View Detailed Data"):
    col1, col2 = st.columns([3, 1])
    
    with col1:
        # Display data table with formatting
        display_df = filtered_df.copy()
        display_df['Percentage'] = (display_df['occurrence_count'] / total_responses * 100).round(1)
        display_df['Percentage'] = display_df['Percentage'].astype(str) + '%'
        display_df['Rank'] = display_df['occurrence_count'].rank(ascending=False, method='dense').astype(int)
        
        # Reorder columns
        display_df = display_df[['Rank', 'primary concern', 'occurrence_count', 'Percentage']]
        display_df.columns = ['Rank', 'Concern Category', 'Mentions', 'Percentage of Total']
        
        st.dataframe(
            display_df,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Rank": st.column_config.NumberColumn(width="small"),
                "Concern Category": st.column_config.TextColumn(width="medium"),
                "Mentions": st.column_config.NumberColumn(width="medium"),
                "Percentage of Total": st.column_config.TextColumn(width="small"),
            }
        )
    
    with col2:
        # Quick stats
        st.markdown("**Quick Statistics**")
        st.metric("Total Mentions", f"{total_responses:,}")
        st.metric("Unique Categories", len(filtered_df))
        st.metric("Mean Mentions", f"{filtered_df['occurrence_count'].mean():.1f}")
        st.metric("Median Mentions", f"{filtered_df['occurrence_count'].median():.0f}")
        st.metric("Std Deviation", f"{filtered_df['occurrence_count'].std():.1f}")

# ========== RECOMMENDATIONS SECTION ==========
st.markdown("---")
st.subheader("💡 Recommendations Based on Data")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    **🎯 Priority Actions:**
    
    1. **Pay & Benefits Review** (764 mentions)
       - Conduct compensation benchmarking study
       - Review benefits package competitiveness
       - Consider retention bonuses for high-risk roles
    
    2. **Behavior & Discipline Systems** (618 mentions)
       - Implement PBIS (Positive Behavioral Interventions)
       - Review and revise discipline policies
       - Provide de-escalation training for staff
    
    3. **Transportation Solutions** (345 mentions)
       - Review bus routes and schedules
       - Consider staggered start times
       - Investigate carpool/rideshare programs
    """)

with col2:
    st.markdown("""
    **📈 Monitoring Recommendations:**
    
    1. **Quarterly Pulse Surveys**
       - Track top concerns over time
       - Identify emerging issues early
    
    2. **Focus Groups**
       - Deep dive into top 3 concerns
       - Gather qualitative feedback
    
    3. **Action Plan Tracking**
       - Assign owners to each concern category
       - Track resolution progress monthly
    
    4. **Comparitive Analysis**
       - Compare against district/state averages
       - Identify best practices from high-performing schools
    """)

# ========== FOOTER ==========
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.caption(f"📊 Data Source: Staff Concerns Survey - {df.shape[0]} categories")
with col2:
    st.caption(f"📅 Last Updated: {pd.Timestamp.now().strftime('%Y-%m-%d')}")
with col3:
    st.caption("🔒 Confidential - For Internal Use Only")