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
        st.success(f"✅ Added: {new_song}")

    def display_playlist(self):
        songs = []
        current = self.head
        while current:
            songs.append(current)
            current = current.next_song
        return songs

    def play_current_song(self):
        if self.current_song:
            st.info(f"🎶 Now playing: {self.current_song}")
        else:
            st.warning("Playlist is empty.")

    def next_song(self):
        if self.current_song and self.current_song.next_song:
            self.current_song = self.current_song.next_song
        else:
            st.warning("End of playlist")

    def prev_song(self):
        if self.current_song == self.head:
            st.warning("Already at first song")
            return
        cur = self.head
        while cur.next_song != self.current_song:
            cur = cur.next_song
        self.current_song = cur

    def delete_song(self, title):
        cur = self.head
        prev = None
        while cur:
            if cur.title == title:
                if prev:
                    prev.next_song = cur.next_song
                else:
                    self.head = cur.next_song
                if self.current_song == cur:
                    self.current_song = self.head
                self.length -= 1
                st.success(f"🗑️ Deleted: {title}")
                return
            prev = cur
            cur = cur.next_song
        st.error("Song not found")

# ---------------- App ----------------
st.set_page_config(page_title="Music Playlist", layout="centered")
st.title("🎧 Music Playlist Player")

# --- Session State ---
if "playlist" not in st.session_state:
    st.session_state.playlist = MusicPlaylist()
if "song_files" not in st.session_state:
    st.session_state.song_files = {}
if "is_playing" not in st.session_state:
    st.session_state.is_playing = False

playlist = st.session_state.playlist

# ---------------- Add Song ----------------
with st.expander("➕ Add New Song"):
    title = st.text_input("Song Title")
    artist = st.text_input("Artist")
    if st.button("Add Song 🎵"):
        if title and artist:
            playlist.add_song(title, artist)
        else:
            st.warning("Please fill both fields")

# ---------------- Upload Song ----------------
with st.expander("🎧 Upload Audio File"):
    up_title = st.text_input("Song Title (must match)")
    file = st.file_uploader("Upload mp3 / wav", type=["mp3", "wav"])
    if st.button("Attach File"):
        if up_title and file:
            st.session_state.song_files[up_title] = file
            st.success("Audio file attached")
        else:
            st.warning("Missing title or file")

# ---------------- Playlist View ----------------
st.subheader("📜 Playlist")

songs = playlist.display_playlist()

if songs:
    for s in songs:
        if playlist.current_song == s:
            st.markdown(f"👉 **🎵 {s.title} — {s.artist}**")
        else:
            st.markdown(f"- {s.title} — {s.artist}")
else:
    st.info("Playlist is empty")

# ---------------- Controls ----------------
st.divider()
st.subheader("🎛️ Player Controls")

c1, c2, c3, c4 = st.columns(4)

with c1:
    if st.button("⏪"):
        playlist.prev_song()
        st.session_state.is_playing = False

with c2:
    if st.button("▶️"):
        playlist.play_current_song()
        st.session_state.is_playing = True

with c3:
    if st.button("⏩"):
        playlist.next_song()
        st.session_state.is_playing = False

with c4:
    if st.button("⏹️"):
        st.session_state.is_playing = False

# ---------------- Audio Player ----------------
st.divider()
st.subheader("🔊 Now Playing")

current = playlist.current_song

if current:
    st.write(f"🎶 **{current.title}** — {current.artist}")

    if (
        st.session_state.is_playing
        and current.title in st.session_state.song_files
    ):
        st.audio(st.session_state.song_files[current.title])
    elif current.title not in st.session_state.song_files:
        st.warning("No audio file attached")
else:
    st.info("No song selected")

st.divider()
st.caption(f"Total songs: {playlist.length}")
