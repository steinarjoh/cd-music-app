from .db import db
from .models import Artist, Album, Track




def seed_all():
# Avoid duplicating on repeated runs: check if seeded
if Artist.query.first():
print('Looks already seeded — skipping')
return


a1 = Artist(name='The Example Band')
db.session.add(a1)
db.session.flush()


al1 = Album(title='Greatest Hits', release_year=1999, artist_id=a1.id)
db.session.add(al1)
db.session.flush()


t1 = Track(title='Hit Single', duration_seconds=210, track_number=1, album_id=al1.id)
t2 = Track(title='Other Song', duration_seconds=185, track_number=2, album_id=al1.id)
db.session.add_all([t1, t2])


db.session.commit()
print('Seeded sample data')