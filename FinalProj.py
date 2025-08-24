import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

st.set_page_config(page_title="Spotify Data Analysis", page_icon="spotify.ico", layout="wide")

df1=pd.read_csv("artists.csv")
df2=pd.read_json("Stream.json")
 

def display_artist_dashboard(data):
    st.title("Artist Dashboard")
    artist_stats = data.groupby('artistName').agg(
        total_play_time=pd.NamedAgg(column='msPlayed', aggfunc='sum'),
        track_count=pd.NamedAgg(column='trackName', aggfunc='nunique')
    ).reset_index()
    artist_stats['total_play_time_hours'] = artist_stats['total_play_time'] / (1000 * 60 * 60)
    artist_stats['total_play_time_minutes'] = artist_stats['total_play_time'] / (1000 * 60)
    
    col1,col2=st.columns([1.2,1])
    with col1:
        st.write("### Top 10 Most Listened Artists")
        top_10_artists = artist_stats.sort_values(by='total_play_time_hours', ascending=False).head(10)
        top_10_artists=top_10_artists[['artistName', 'total_play_time_hours','track_count']].reset_index(drop=True)
        top_10_artists.index = top_10_artists.index + 1
        st.dataframe(top_10_artists)
    
    with col2:
        fig = px.pie(top_10_artists, values='total_play_time_hours', names='artistName',
                labels={'artistName': 'Artist Name', 'total_play_time_hours': 'Total Play Time (Hours)'},
                width=400,height=400)

        st.plotly_chart(fig)
    artist_name = st.selectbox("Select an artist to explore in top 10", top_10_artists, index=0)
    st.header(f"Exploring {artist_name}")
    display_artist_info(data, artist_name)
    st.header(f"Bar Plot for {artist_name}")
    plot_bar_plot(data, artist_name)
    st.header("Box Plot")
    plot_box_plot(data, artist_name)
    st.header("Line Chart")
    plot_line_chart(data, artist_name)

def plot_bar_plot(data, artist_name):
    artist_data = data[data['artistName'] == artist_name].copy()
    track_play_times = artist_data.groupby('trackName')['msPlayed'].sum()
    track_play_times_hours = track_play_times / (1000 * 60 * 60)
    track_play_times_hours = track_play_times_hours.reset_index()
    track_play_times_hours.columns = ['trackName', 'Total_Play_Time_Hours']

    num_tracks = len(track_play_times_hours)
    
    fig_height = min(num_tracks * 0.4, 15)
    plt.figure(figsize=(12, fig_height))
    
    ax = sns.barplot(
        x='Total_Play_Time_Hours', 
        y='trackName', 
        data=track_play_times_hours.sort_values(by='Total_Play_Time_Hours', ascending=False),
        palette='viridis'
    )

    ax.set_facecolor('black')
    plt.gcf().set_facecolor('black')

    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.title.set_color('white')
    ax.tick_params(axis='both', colors='white')
    plt.xticks(color='white')
    plt.yticks(color='white')

    plt.title(f'Total Play Time for {artist_name} (in hours)')
    plt.xlabel('Total Play Time (hours)')
    plt.ylabel('Track Name')
    ax.grid(True, linestyle='--', color='gray', linewidth=0.5, alpha=0.7)
    st.pyplot(plt)

def datafetch(data,artist):
    return data[data['artistName'].str.contains(artist,na=False,case=False)]

def display_artist_info(data, artist_name):
    artist_data = data[data['artistName'] == artist_name].copy()
    artist_data['endTime'] = pd.to_datetime(artist_data['endTime'])
    artist_data['Played_Minutes'] = artist_data['msPlayed'] / (1000 * 60)
    artist_data['Played_Hours'] = artist_data['msPlayed'] / (1000 * 60 * 60)
    aggregated_tracks = artist_data.groupby('trackName').agg(
        Played_Minutes=pd.NamedAgg(column='Played_Minutes', aggfunc='sum'),
        Played_Hours=pd.NamedAgg(column='Played_Hours', aggfunc='sum'),
        last_played_date=pd.NamedAgg(column='endTime', aggfunc='max')
    ).reset_index()

    total_play_time_minutes = aggregated_tracks['Played_Minutes'].sum()
    total_play_time_hours = aggregated_tracks['Played_Hours'].sum()
    track_count = aggregated_tracks['trackName'].nunique()
    
    st.write(f"**Total Play Time:** {total_play_time_hours:.2f} hours ({total_play_time_minutes:.2f} minutes) for {artist_name}")
    st.write(f"**Number of Tracks:** {track_count}")
    top_tracks = aggregated_tracks[['trackName', 'Played_Minutes', 'Played_Hours', 'last_played_date']] \
        .sort_values(by='Played_Minutes', ascending=False) \
        .reset_index(drop=True) \
        .head(10)
    top_tracks['last_played_date'] = top_tracks['last_played_date'].dt.strftime('%Y-%m-%d')
    top_tracks['Played_Minutes'] = top_tracks['Played_Minutes'].round(2)
    top_tracks['Played_Hours'] = top_tracks['Played_Hours'].round(2)
    top_tracks.index=top_tracks.index+1

    st.write("**Top Tracks:**")
    st.write(top_tracks)
 
def plot_pie_chart(data, artist_name):
    artist_data = data[data['artistName'] == artist_name]
    track_play_times = artist_data.groupby('trackName')['msPlayed'].sum()
    track_play_times_minutes = track_play_times / (1000 * 60)
    pie_data = pd.DataFrame({
        'Track Name': track_play_times_minutes.index,
        'Play Time (minutes)': track_play_times_minutes.values
    })
    fig = px.pie(
        pie_data,
        names='Track Name',
        values='Play Time (minutes)',
        title=f'Play Time Distribution for {artist_name} (in minutes)',
        hole=0.3
    )
    fig.update_layout(
        plot_bgcolor='black',
        paper_bgcolor='black',
        font_color='white'
    )

    st.plotly_chart(fig, use_container_width=True)

def plot_line_chart(data, artist_name):
    artist_data = data[data['artistName'] == artist_name]
    artist_data['endTime'] = pd.to_datetime(artist_data['endTime'])
    time_series = artist_data.groupby(artist_data['endTime'].dt.date).agg(
        total_play_time=('msPlayed', lambda x: x.sum() / (1000 * 60 * 60)),
        track_names=('trackName', lambda x: ', '.join(x.unique()))
    ).reset_index()

    fig = px.line(
        time_series,
        x='endTime',
        y='total_play_time',
        labels={'endTime': 'Date', 'total_play_time': 'Total Play Time (hours)'},
        title=f'Listening Trends for {artist_name}',
        hover_data={'track_names': True}
    )
    fig.update_layout(
        plot_bgcolor='black',
        paper_bgcolor='black',
        font_color='white'
    )
    st.plotly_chart(fig, use_container_width=True)

def plot_histogram(data, artist_name):
    artist_data = data[data['artistName'] == artist_name]
    artist_data['Play Time (minutes)'] = artist_data['msPlayed'] / (1000 * 60)  # Convert to minutes

    fig = px.histogram(
        artist_data,
        x='Play Time (minutes)',
        nbins=30,
        labels={'Play Time (minutes)': 'Play Time (minutes)'},
        title=f'Distribution of Play Time for {artist_name}',
        hover_data={'trackName': True}
    )
    fig.update_layout(
        plot_bgcolor='black',
        paper_bgcolor='black',
        font_color='white'
    )
    st.plotly_chart(fig, use_container_width=True)

def plot_box_plot(data, artist_name):
    artist_data = data[data['artistName'] == artist_name]
    artist_data['Play Time (minutes)'] = artist_data['msPlayed'] / (1000 * 60)  # Convert to minutes

    fig = px.box(
        artist_data,
        x='trackName',
        y='Play Time (minutes)',
        title=f'Play Time Distribution by Track for {artist_name}',
        hover_data={'trackName': True}
    )
    fig.update_layout(
        plot_bgcolor='black',
        paper_bgcolor='black',
        font_color='white'
    )
    st.plotly_chart(fig, use_container_width=True)

def plot_heatmap(data):
    data['endTime'] = pd.to_datetime(data['endTime'])
    data['Hour'] = data['endTime'].dt.hour
    data['Day'] = data['endTime'].dt.day_name()
    heatmap_data = data.groupby(['Day', 'Hour']).agg(
        total_play_time=('msPlayed', lambda x: x.sum() / (1000 * 60 * 60))
    ).reset_index()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    heatmap_data['Day'] = pd.Categorical(heatmap_data['Day'], categories=day_order, ordered=True)

    heatmap_pivot = heatmap_data.pivot(index='Day', columns='Hour', values='total_play_time').fillna(0)

    fig = px.imshow(
        heatmap_pivot,
        labels=dict(x="Hour of Day", y="Day of Week", color="Total Play Time (hours)"),
        x=heatmap_pivot.columns,
        y=heatmap_pivot.index,
        color_continuous_scale='Viridis',
        aspect="auto"  
    )
    fig.update_layout(
        title="Heatmap of Play Time by Day and Hour",
        xaxis_nticks=24,
        yaxis_nticks=7,
        plot_bgcolor='black',
        paper_bgcolor='black',
        font_color='white'
    )
    st.plotly_chart(fig, use_container_width=True)

def plot_scatter_plot(data):
    data['Play Time (minutes)'] = data['msPlayed'] / (1000 * 60) 
    fig = px.scatter(
        data,
        x='trackName',
        y='Play Time (minutes)',
        size='msPlayed',
        color='artistName',
        title='Play Time vs. Track Name',
        hover_data={'trackName': True}
    )
    fig.update_layout(
        plot_bgcolor='black',
        paper_bgcolor='black',
        font_color='white'
    )
    st.plotly_chart(fig, use_container_width=True)

image_path='spotify.png'
st.sidebar.image(image_path, use_column_width=True)
st.sidebar.header("Spotify Data Analysis")
tab_names = ["Artist","Trends","Heatmap","More Plots"]
sidebar=st.sidebar.selectbox('Select the page',options=['Home','Dataset'])
if sidebar=='Home':
    sdr=st.sidebar.selectbox('To Open Artists Click on the below select box',options=['Default','Artists'])
    if sdr=='Default':
        tabs=st.tabs(['Intro','Dashboard'])
        with tabs[1]:
            display_artist_dashboard(df2)
        with tabs[0]:
            st.title("Welcome to the Spotify Data Analysis Project by Amit Bangar 🎵")

            st.markdown("""
            In this project It'll be Analyzing data Of Streaming History in the Visualized form to get Insightful data.
            #### Features:
            - **Visualize Playtime**: See how much time you've spent listening to your favorite artists.
            - **Top Tracks**: Discover the most played tracks of each artist.
            - **Interactive Charts**: Explore data through interactive charts and graphs.
            - **Dataset Upload Support**: Users can upload thier own spotify dataset to get insigts from data.

            #### How to Use:

            1. **Select Dashboard Tab**: Click on it To get Look at my Streaming History and my top 10 listened Artists.
            2. **Select an Artist**: Switch to Artists in the selectbox from the sidebar to get started.
            3. **Explore Data**: View detailed playtime and track information.
            4. **Visualize Trends**: Use various charts to understand your listening habits.
            5. **Upload Your Own Data**: In the Sidebar in the Home Selectbox Choose Dataset option to get Started.
            """)

            if st.button('Get Started'):
                st.write("Select an artist from the sidebar to begin exploring your music data!")


    elif sdr=='Artists':
        tabs = st.tabs(tab_names)
        with tabs[0]:
            st.sidebar.header('Select Artist')
            sort=df1.sort_values(by='popularity',ascending=False).drop_duplicates(subset=['name']).reset_index()
            artiststop10=sort['name'].loc[:10000]
            artisttop10 = artiststop10.tolist()

            a=st.sidebar.selectbox("Artists",options=artiststop10,index=artisttop10.index('Karan Aujla'))
            st.sidebar.write(f"Go to Artists tab to view result for {a}")
            if a:
                st.header(f"My Streaming of {a}")
                art=datafetch(df2,a)
                display_artist_info(art,a)
                st.header(f"Bar Plot for {a}")
                plot_bar_plot(art, a)
                st.header("Pie Chart")
                plot_pie_chart(art, a)
        with tabs[1]:
            st.header("Line Chart")
            plot_line_chart(art, a)
        with tabs[2]:
            st.header(f"Heatmap for {a}")
            plot_heatmap(art)
        with tabs[3]:
            st.header("Box Plot")
            plot_box_plot(art,a)
            st.header("Histogram")
            plot_histogram(art, a)
            st.header("Scatter Plot")
            plot_scatter_plot(art)

elif sidebar=='Dataset':
    uploaded_file = st.sidebar.file_uploader("Upload your music streaming data for analysis.", type=['csv', 'xlsx','json'])
    if uploaded_file is not None:
        if uploaded_file.name.endswith('json'):
            data = pd.read_json(uploaded_file)
        elif uploaded_file.name.endswith('csv'):
            data = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith('xlsx'):
                data = pd.read_excel(uploaded_file)
        st.sidebar.write("Data Read Sucessfully!")
        tab_names = ["Artist Dashboard", "Select Artist"]
        tabs = st.tabs(tab_names)

        with tabs[0]:
            display_artist_dashboard(data)

        with tabs[1]:
            st.header('Select Artist')
            sort=df1.sort_values(by='popularity',ascending=False).drop_duplicates(subset=['name']).reset_index()
            artiststop10=sort['name'].loc[:10000]
            artisttop10 = artiststop10.tolist()
            a=st.selectbox("Artists",options=artiststop10.unique(),index=0)
            if a:
                st.header(f"Streaming of {a}")
                art=datafetch(data,a)
                display_artist_info(art,a)
                st.header(f"Bar Plot for {a}")
                plot_bar_plot(art, a)
                st.header("Pie Chart")
                plot_pie_chart(art, a)
                st.header("Line Chart")
                plot_line_chart(art, a)
                st.header("Histogram")
                plot_histogram(art, a)
                st.header("Box Plot")
                plot_box_plot(art,a)
                st.header("Heatmap")
                plot_heatmap(art)
                st.header("Scatter Plo t")
                plot_scatter_plot(art)
            
    else:
        st.write("Please upload a valid file to proceed with the analysis.")
