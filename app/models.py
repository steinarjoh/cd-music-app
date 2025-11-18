from .db import db
from datetime import datetime


class Artist(db.Model):
__tablename__ = 'artists'
id = db.Column(db.Integer, primary_key=True)
name = db.Column(db.String(255), nullable=False, unique=True)
created_at = db.Column(db.DateTime, default=datetime.utcnow)


albums = db.relationship('Album', backref='artist', cascade='all, delete-orphan')


def to_dict(self):
return {'id': self.id, 'name': self.name}


class Album(db.Model):
__tablename__ = 'albums'
id = db.Column(db.Integer, primary_key=True)
title = db.Column(db.String(255), nullable=False)
release_year = db.Column(db.Integer)
artist_id = db.Column(db.Integer, db.ForeignKey('artists.id'), nullable=False)
created_at = db.Column(db.DateTime, default=datetime.utcnow)


tracks = db.relationship('Track', backref='album', cascade='all, delete-orphan')


def to_dict(self, include_tracks=False):
d = {
'id': self.id,
'title': self.title,
'release_year': self.release_year,
'artist_id': self.artist_id,
}
if include_tracks:
d['tracks'] = [t.to_dict() for t in self.tracks]
return d


class Track(db.Model):
__tablename__ = 'tracks'
id = db.Column(db.Integer, primary_key=True)
title = db.Column(db.String(255), nullable=False)
duration_seconds = db.Column(db.Integer)
track_number = db.Column(db.Integer)
album_id = db.Column(db.Integer, db.ForeignKey('albums.id'), nullable=False)


def to_dict(self):
return {
'id': self.id,
'title': self.title,
'duration_seconds': self.duration_seconds,
'track_number': self.track_number,
'album_id': self.album_id,
}