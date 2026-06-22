import streamlit as st
import pickle
import numpy as np
import requests
import warnings

# Shhh. Hide harmless Python warnings.
warnings.filterwarnings('ignore')

st.set_page_config(layout="wide")
st.header("📚 AI Book Recommender System")

model = pickle.load(open('artifacts/model.pkl', 'rb'))
book_names = pickle.load(open('artifacts/book_names.pkl', 'rb'))
final_data = pickle.load(open('artifacts/final_data.pkl', 'rb'))
book_pivot = pickle.load(open('artifacts/book_pivot.pkl', 'rb'))

# --- OUR UPGRADED IMAGE FETCHER ---
def fetch_poster(title):
    try:
        # 1. Grab the old 2004 URL from our data
        raw_url = final_data[final_data['Book-Title'] == title]['Image-URL-L'].iloc[0]
        
        # 2. Upgrade it to a secure HTTPS link (modern browsers block HTTP)
        secure_url = raw_url.replace('http://', 'https://')
        
        # 3. Create a "VIP Pass" (User-Agent) so Amazon doesn't block our bot
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        
        # 4. Ask for the image with our VIP pass
        response = requests.get(secure_url, headers=headers, timeout=2)
        
        if response.status_code == 200:
            return secure_url
        else:
            return "https://dummyimage.com/150x220/cccccc/000000.png&text=No+Cover"
    except:
        # A much more reliable fallback placeholder!
        return "https://dummyimage.com/150x220/cccccc/000000.png&text=No+Cover"
# ----------------------------------

def fetch_recommendations(book_name):
    book_index = np.where(book_pivot.index == book_name)[0][0]
    distances, suggestions = model.kneighbors(book_pivot.iloc[book_index, :].values.reshape(1, -1), n_neighbors=6)
    
    recommended_books = []
    poster_urls = []
    
    for i in range(1, len(suggestions[0])):
        title = book_pivot.index[suggestions[0][i]]
        recommended_books.append(title)
        
        # Pass the title to our upgraded fetcher
        safe_url = fetch_poster(title)
        poster_urls.append(safe_url)
        
    return recommended_books, poster_urls

selected_book = st.selectbox(
    "Type or select a book you liked:",
    book_names
)

if st.button('Show Recommendations'):
    with st.spinner('Asking the AI and fetching posters...'):
        names, posters = fetch_recommendations(selected_book)
        
        st.write(f"### Because you liked **{selected_book}**, you might enjoy:")
        
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.text(names[0])
            st.image(posters[0])
        with col2:
            st.text(names[1])
            st.image(posters[1])
        with col3:
            st.text(names[2])
            st.image(posters[2])
        with col4:
            st.text(names[3])
            st.image(posters[3])
        with col5:
            st.text(names[4])
            st.image(posters[4])