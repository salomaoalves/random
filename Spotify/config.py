import os
from contextlib import contextmanager
import spotipy
import spotipy.util as util
from spotipy.oauth2 import SpotifyClientCredentials, SpotifyOAuth


def get_uri(spotify_uri):
    '''Get the last set of char of a open.spotify uri'''
    return spotify_uri.split("/")[-1].split("?")[0]


def connect(scope=''):
    '''Connect with Spotify API - to get its dats
        get the dev credentials (ClientId, ClientSecret, RedirectUrl) in https://developer.spotify.com/
         and add them to env vars to be able to log in to the account
        @param scope        a declaration of what permissions your app needs from the user; when empty, no login is done
    '''

    with_user = scope!=''
    try:
        if not with_user: # get public data
            sp = spotipy.Spotify(
                client_credentials_manager = SpotifyClientCredentials())
        else: # get user data
            sp = spotipy.Spotify(
                auth_manager=SpotifyOAuth(scope=scope))
    except Exception as e:
        raise RuntimeError('Unable to connect with Spotify') from e
    return sp


# permissions needed to find the user's playlists (private ones too) and to create/update them
PLAYLIST_SCOPE = "playlist-read-private playlist-modify-public playlist-modify-private"


def find_my_playlist(sp, playlist_name):
    '''Return the playlist of the logged user called exactly PLAYLIST_NAME (or None if there is none)'''
    my_id = sp._get("me")["id"]
    page = sp._get("me/playlists", limit=50)
    while True:
        for playlist in page["items"]:
            if playlist and playlist["name"] == playlist_name and playlist["owner"]["id"] == my_id:
                return playlist
        if not page["next"]:
            return None
        page = sp.next(page)


def save_playlist(sp, playlist_name, track_uris, description, public=False):
    '''Put TRACK_URIS in the user's playlist called PLAYLIST_NAME: if the user already has one with this name,
        its details and all its songs are replaced (never a second playlist with the same name); else it is created'''

    details = {"name": playlist_name, "public": public, "description": description}
    # /me/playlists, /playlists/{id} and /playlists/{id}/items: endpoints of the Feb/2026 Spotify API
    playlist = find_my_playlist(sp, playlist_name)
    if playlist: # update it: new details and the PUT replaces all its songs by the first 100
        sp._put(f"playlists/{playlist['id']}", payload=details)
        sp._put(f"playlists/{playlist['id']}/items", payload={"uris": track_uris[:100]})
        action = "updated"
    else:
        playlist = sp._post("me/playlists", payload=details)
        sp._post(f"playlists/{playlist['id']}/items", payload={"uris": track_uris[:100]})
        action = "created"
    for i in range(100, len(track_uris), 100): # spotify allow to add only 100 per time
        sp._post(f"playlists/{playlist['id']}/items", payload={"uris": track_uris[i:i+100]})

    print(f"\nPlaylist '{playlist_name}' {action} with {len(track_uris)} songs: {playlist['external_urls']['spotify']}")
    return playlist


class PlaylistNotAvailable(Exception):
    '''The Spotify API refused to give a playlist (not found, private or made by Spotify)'''


@contextmanager
def playlist_access(playlist_id):
    '''Turn the 403/404 errors of the Spotify API when reading the playlist PLAYLIST_ID into
        a PlaylistNotAvailable that explains why (the API answers 404 also for playlists that open in the app)'''
    try:
        yield
    except spotipy.SpotifyException as e:
        if e.http_status not in (403, 404):
            raise
        if playlist_id.startswith("37i9dQZF1"): # id of the playlists made by Spotify
            reason = ("it is a playlist made by Spotify (editorial, mix, radio, Daily Mix...) and, since Nov/2024, "
                      "the Spotify API doesn't give them to apps. Copy its songs to a playlist of yours and use its link")
        else:
            reason = "check the link (it can also be a private playlist of another user)"
        raise PlaylistNotAvailable(f"Playlist '{playlist_id}' can't be read: {reason}.") from None


def get_isthis_artist_br():
    return ['Adoniran Barbosa'
        , 'Arthur Verocai'
        , 'Karen Dió'
        , 'Mari Froes' 
        , 'Terra Celta'
        , 'Urias'
        , 'Ventania' ]

def get_isthis_artist_latina():
    return ['31 Minutos'
        , 'Balla Et Ses Balladins'
        , 'Las Pastillas'
        , 'Milo j'
        , 'Nicki Nicole' 
        , 'ROSALÍA' ]

def get_isthis_artist():
    return ['Aurora' 
        , 'BABYMETAL' 
        , 'Brutalismus 3000' 
        , 'Creedence Clearwater Revival' 
        , 'Dom Dolla' 
        , 'ghstpunk' 
        , 'Gorillaz' 
        , 'Guma' 
        , 'Indila'
        , 'Jacob Colier'
        , 'Jul' 
        , 'Justin Bieber'
        , 'Kavinsky' 
        , 'Lee Young Ji' 
        , 'Michael Bublé' 
        , 'Otyken' 
        , 'Rondò Veneziano' 
        , 'Saint Levant' 
        , 'Sara Landry' 
        , 'Stromae' 
        , 'The Snake Charmer' 
        , 'The Velvet Sundown' 
        , 'Tinarwen' 
        , 'ZZ Top'
    ]