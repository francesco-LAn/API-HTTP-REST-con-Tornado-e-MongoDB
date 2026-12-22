Manuale di uso del DataBase Mongo:
ENDPOINT DISPONIBILI:
    - http://localhost:8888/media
        Metodi disponibili: 
            - GET: # --- FILTRI ---
                query disponibili: str("category"),str("genre"),int("min_rating")
                Restituisce il campo richiesto, se la richiesta è stata effettuata correttamente
            - POST: # --- CREAZIONE ---
                campi da inserire: str("category"),str("genre"),int("min_rating")
                Restituisce il documento creato con il suo ID di riferimento per poterlo richiamare

    - http://localhost:8888/media/{id_item}
        Metodi disponibili:
            - GET: # --- DI UN SINGOLO DOCUMENTO ---
                restituisce un dizionario contenente tutti i campi relativi all'ID, se esistente nel DataBase

            - PUT: # --- AGGIORNAMENTO ---
                modifica il documento relativo all'ID di riferimento, se un campo non è viene ripetuto esso viene perso.
                Restituisce il nuovo documento aggiornato

            - DELETE: # --- ELIMINAZIONE ---
                elimina il documento nel DB relativo all'ID
                Non restituisce messaggio, status code 204 (senza body)


