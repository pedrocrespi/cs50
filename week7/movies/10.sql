SELECT DISTINCT p.name FROM people AS p JOIN directors AS d ON d.person_id = p.id JOIN ratings   AS r ON r.movie_id  = d.movie_id WHERE r.rating >= 9.0;
