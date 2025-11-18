from flask import request, jsonify, Blueprint
a = Artist.query.get_or_404(artist_id)
return jsonify(a.to_dict())


@bp.route('/artists/<int:artist_id>', methods=['PUT'])
def update_artist(artist_id):
a = Artist.query.get_or_404(artist_id)
data = request.get_json() or {}
a.name = data.get('name', a.name)
db.session.commit()
return jsonify(a.to_dict())


@bp.route('/artists/<int:artist_id>', methods=['DELETE'])
def delete_artist(artist_id):
a = Artist.query.get_or_404(artist_id)
db.session.delete(a)
db.session.commit()
return '', 204


# Albums
@bp.route('/albums', methods=['GET'])
def list_albums():
albums = Album.query.all()
return jsonify([al.to_dict() for al in albums])


@bp.route('/albums', methods=['POST'])
def create_album():
data = request.get_json() or {}
title = data.get('title')
artist_id = data.get('artist_id')
if not title or not artist_id:
return jsonify({'error': 'title and artist_id required'}), 400
album = Album(title=title, release_year=data.get('release_year'), artist_id=artist_id)
db.session.add(album)
db.session.commit()
return jsonify(album.to_dict()), 201


@bp.route('/albums/<int:album_id>', methods=['GET'])
def get_album(album_id):
include_tracks = request.args.get('tracks') == 'true'
al = Album.query.get_or_404(album_id)
return jsonify(al.to_dict(include_tracks=include_tracks))


@bp.route('/albums/<int:album_id>', methods=['PUT'])
def update_album(album_id):
al = Album.query.get_or_404(album_id)
data = request.get_json() or {}
al.title = data.get('title', al.title)
al.release_year = data.get('release_year', al.release_year)
db.session.commit()
return jsonify(al.to_dict())


@bp.route('/albums/<int:album_id>', methods=['DELETE'])
def delete_album(album_id):
al = Album.query.get_or_404(album_id)
db.session.delete(al)
db.session.commit()
return '', 204


# Tracks
@bp.route('/albums/<int:album_id>/tracks', methods=['POST'])
def add_track(album_id):
Album.query.get_or_404(album_id)
data = request.get_json() or {}
title = data.get('title')
if not title:
return jsonify({'error': 'title required'}), 400
t = Track(
title=title,
duration_seconds=data.get('duration_seconds'),
track_number=data.get('track_number'),
album_id=album_id,
)
db.session.add(t)
db.session.commit()
return jsonify(t.to_dict()), 201


@bp.route('/tracks/<int:track_id>', methods=['PUT'])
def update_track(track_id):
t = Track.query.get_or_404(track_id)
data = request.get_json() or {}
t.title = data.get('title', t.title)
t.duration_seconds = data.get('duration_seconds', t.duration_seconds)
t.track_number = data.get('track_number', t.track_number)
db.session.commit()
return jsonify(t.to_dict())


@bp.route('/tracks/<int:track_id>', methods=['DELETE'])
def delete_track(track_id):
t = Track.query.get_or_404(track_id)
db.session.delete(t)
db.session.commit()
return '', 204




def register_routes(app):
app.register_blueprint(bp)
@app.route('/')
def index():
return {'ok': True, 'api': '/api'}