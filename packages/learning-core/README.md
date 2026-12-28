# Learning core

The pure advance function consumes one validated, non-replayed step in
tenths of a point. The web backend owns authorization, answer verification,
deduplication and persistence. The database owns the best-score percentage
and mastery snapshot. The schedule function uses ts-fsrs 6.0.1 with fuzz disabled.
The caller supplies the server review time and persisted card state. Rating
again maps to Again and good to Good. The server commits card and review
together under the card lock.
