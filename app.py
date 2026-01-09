import streamlit as st

# --- Song Class ---
class Song:
    def __init__(self, title, artist):
        self.title = title
        self.artist = artist
        self.next_song = None

    def __str__(self):
        return f"{self.title} by {self.artist}"

# --- MusicPlaylist Class ---
class MusicPlaylist:
    def __init__(self):
        self.head = None
        self.current_song = None
        self.length = 0

    def add_song(self, title, artist):
        new_song = Song(title, artist)
        if self.head is None:
            self.head = new_song
            self.current_song = new_song
        else:
            current = self.head
            while current.next_song:
                current = current.next_song
            current.next_song = new_song
        self.length += 1
        st.success(f"Added: {new_song}")

    def display_playlist(self):
        if self.head is None:
            return []

        playlist_songs = []
        current = self.head
        count = 1
        while current:
            playlist_songs.append(f"{count}. {current.title} by {current.artist}")
            current = current.next_song
            count += 1
        return playlist_songs

    def play_current_song(self):
        if self.current_song:
            st.info(f"Now playing: {self.current_song}")
        else:
            st.warning("Playlist is empty or no song is selected.")

    def next_song(self):
        if self.current_song and self.current_song.next_song:
            self.current_song = self.current_song.next_song
        elif self.current_song:
            st.warning("End of playlist.")
        else:
            st.warning("Playlist is empty.")

    def prev_song(self):
        if self.head is None or self.current_song is None:
            st.warning("Playlist is empty.")
            return
        if self.current_song == self.head:
            st.warning("Already at first song.")
            return

        current = self.head
        while current.next_song != self.current_song:
            current = current.next_song
        self.current_song = current

    def get_length(self):
        return self.length

    def delete_song(self, title):
        if self.head is None:
            st.error("Playlist is empty.")
            return

        if self.head.title == title:
            if self.current_song == self.head:
                self.current_song = self.head.next_song
            self.head = self.head.next_song
            self.length -= 1
            st.success(f"Deleted: {title}")
            return

        current = self.head
        prev = None
        while current and current.title != title:
            prev = current
            current = current.next_song

        if current:
            prev.next_song = current.next_song
            if self.current_song == current:
                self.current_song = prev
            self.length -= 1
            st.success(f"Deleted: {title}")
        else:
            st.error(f"Song '{title}' not found.")

# ----------------- Streamlit App -----------------
st.title("🎶 Music Playlist App")

# --- Session State ---
if 'playlist' not in st.session_state:
    st.session_state.playlist = MusicPlaylist()

if 'song_files' not in st.session_state:
    st.session_state.song_files = {}

if 'is_playing' not in st.session_state:
    st.session_state.is_playing = False

# ----------------- Sidebar -----------------
st.sidebar.header("Add New Song")
new_title = st.sidebar.text_input("Title")
new_artist = st.sidebar.text_input("Artist")

if st.sidebar.button("Add Song"):
    if new_title and new_artist:
        st.session_state.playlist.add_song(new_title, new_artist)
    else:
        st.sidebar.warning("Enter title and artist")

st.sidebar.markdown("--- 🎧")
st.sidebar.header("Upload Song File")

upload_title = st.sidebar.text_input("Song Title (match playlist)")
uploaded_file = st.sidebar.file_uploader(
    "Upload audio file",
    type=["mp3", "wav"]
)

if st.sidebar.button("Attach File"):
    if upload_title and uploaded_file:
        st.session_state.song_files[upload_title] = uploaded_file
        st.sidebar.success(f"Attached file to '{upload_title}'")
    else:
        st.sidebar.warning("Please provide title and file")

st.sidebar.markdown("--- 🗑️")
st.sidebar.header("Delete Song")
delete_title = st.sidebar.text_input("Song Title to Delete")
if st.sidebar.button("Delete"):
    st.session_state.playlist.delete_song(delete_title)

# ----------------- Playlist Display -----------------
st.header("Your Playlist")
playlist_content = st.session_state.playlist.display_playlist()

if playlist_content:
    for song in playlist_content:
        st.write(song)
else:
    st.write("Playlist is empty.")

st.markdown("--- 🎶")

# ----------------- Playback Controls -----------------
st.header("Playback Controls")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("⏪ Previous"):
        st.session_state.playlist.prev_song()
        st.session_state.playlist.play_current_song()
        st.session_state.is_playing = False

with col2:
    if st.button("▶️ Play"):
        st.session_state.playlist.play_current_song()
        st.session_state.is_playing = True

with col3:
    if st.button("⏩ Next"):
        st.session_state.playlist.next_song()
        st.session_state.playlist.play_current_song()
        st.session_state.is_playing = False

# ----------------- Audio Player -----------------
st.markdown("--- 🔊")
st.header("Now Playing")

current = st.session_state.playlist.current_song

col_play, col_stop = st.columns(2)

with col_play:
    if st.button("▶️ Play Audio"):
        if current and current.title in st.session_state.song_files:
            st.session_state.is_playing = True
        else:
            st.warning("No audio file attached.")

with col_stop:
    if st.button("⏹ Stop"):
        st.session_state.is_playing = False

if st.session_state.is_playing and current:
    audio = st.session_state.song_files.get(current.title)
    if audio:
        st.audio(audio)

st.markdown("---")
st.write(f"Total songs: {st.session_state.playlist.get_length()}")
