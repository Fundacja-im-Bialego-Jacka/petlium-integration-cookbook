# Resolve a scientific name

For a known domestic species, request `GET /v1/species/{id}`. Find the entry in taxa with is_primary set to true. Use that entry's ID with `GET /v1/taxa/{id}`. Display scientific_name and rank together. If parent exists, its ID opens the next level. Stop at a missing parent.

For a scientific search, try `GET /v1/taxa?q=Canis&rank=genus`. Compare scientific_name, rank and parent before selecting. A synonym can help explain a match. Keep the accepted record's ID.

A domestic group may lack an exact taxonomic counterpart. Leave that link empty until reviewed.
