import asyncio
import tornado.web
import tornado.escape
import json
from bson import ObjectId
from pymongo import AsyncMongoClient

client = AsyncMongoClient("mongodb://localhost:27017")
db = client["media_db"]
media_collection = db["media"]

class MediaHandler(tornado.web.RequestHandler):

    async def get(self):
        filtro_generale = []  #Dizionari che corrisponde al filtro della query, totale che comprende i vari campi ({},{})

        title = self.get_query_argument("title", None)      #get query arg. da errore se il campo non c'è, con None viene assegnato questo in caso di mancato ritrovamento
        category = self.get_query_argument("category",None)
        genre = self.get_query_argument("genre",None)
        min_rating = self.get_query_argument("min_rating",None)

        lista_query = [title,category,genre,min_rating]
        filtro_elementi =  {}

        if title:
            filtro_elementi["title"] = title

        if category:  
            if category == "film" or category == "serie":
                filtro_elementi["category"] = category
            else:
                self.set_status(404)    #!STATUS CODE ERROR 404
                pass

        if genre:    
            filtro_elementi["genre"] = genre

        if min_rating: #Min rating è sicuramente intero, dato che viene controllato prima dell'inserimento
            if  1 <= min_rating <= 10:
                filtro_elementi["rating"] = {"$gte":int(min_rating)}            #Query con chiave rating corrisponde a : {"$gte":voto}  cerco i voti maggiori o uguali a quello
            else:
                self.set_status(404)    #!STATUS CODE ERROR 404
                pass

        richiesta = await media_collection.find(filtro_elementi).to_list()
        for riga in richiesta:
            riga["_id"] = str(riga["_id"])      #Converto ogni ID, in ogni riga del documento, in stringa stampabile

        self.write({"richiesta":richiesta})     #Invia la risposta al client
        return

    async def post(self):
        body = json.loads(self.request.body)    #Ottengo il body dalla richiesta e lo converto in dizionario
        if "title" not in body or "category" not in body or "genre" not in body or "rating" not in body:
            self.set_status(404)       #!Error 404
            self.write({"errore":"servono title,category,genre,rating"})
            return 

        if type(body["rating"]) is not int:
            print(body["rating"])
            self.set_status(404)
            self.write({"errore":"il valore rating deve essere di tipo intero"})
            return

        if body["rating"] < 1 or body["rating"] > 10:         #Se il valore del raging è fuori dal range
            self.set_status(404)
            self.write({"errore":"il valore rating deve rientrare tra 1 e 10"})    
            return      

        if body["category"] != "film" and  body["category"] != "serie":
            self.set_status(404)
            self.write({"errore":"category può essere solo o 'film' o 'serie' "})    
            return 

               
        risultato = await media_collection.insert_one(body)   #Inserisco nel database la riga, si crea un ID
        body["_id"] = str(risultato.inserted_id)        #Dato che body va inviato come risposta con l-ID devo convertirlo in stringa

        self.set_status(201)                            #*Status di operazione eseguita correttamente,  1 indica che è stato creato qualcosa
        self.set_header("Location", "/media/" + body["_id"])
        #Aggiungo il campo Location tra gli header, serve per comunicare all-host qual'è l'endopint esatto per ricavare direttamente i dati sul documento creato ora
        # percorso media e poi l'ID è infatti l'endpoint da inserire per accedervi
        self.write(body)
        pass


class MediaHandler_id(tornado.web.RequestHandler):

    async def get(self, id):                        #CASO della richieta di un dato preciso tramite ID
        if not ObjectId.is_valid(id):               #Se l-ID passato non è valido nella conversione
            self.set_status(404)                    #Status code impostato a 404, richiesta errata
            self.write({"errore": "codice errato"})
            return

        else:
            studente = await media_collection.find_one({"_id": ObjectId(id)})
            if studente is None:
                self.set_status(404)
                self.write({"errore": "documento non trovato"})
                return

            studente["_id"] = id
            self.write(studente) 
            return
        

    async def put(self,id):
        body = json.loads(self.request.body)    #Ottengo il body dalla richiesta e lo converto in dizionario
        if "title" not in body or "category" not in body or "genre" not in body or "rating" not in body:
            self.set_status(404)       #!Error 404
            self.write({"errore":"servono title,category,genre,rating"})
            return 

        if type(body["rating"]) is not int:
            print(body["rating"])
            self.set_status(404)
            self.write({"errore":"il valore rating deve essere di tipo intero"})
            return

        if body["rating"] < 1 or body["rating"] > 10:         #Se il valore del raging è fuori dal range
            self.set_status(404)
            self.write({"errore":"il valore rating deve rientrare tra 1 e 10"})    
            return      

        if body["category"] != "film" and  body["category"] != "serie":
            self.set_status(404)
            self.write({"errore":"category può essere solo o 'film' o 'serie' "})    
            return 
        
        if not ObjectId.is_valid(id):
            self.set_status(404)                    #Status code impostato a 404, richiesta errata
            self.write({"errore": "Codice errato"})
            return

        #Converto nel tipo del ID corretto utilizzabile dal MongoDB
        modifica = await media_collection.replace_one({"_id":ObjectId(id)},body)        #Modifico il documento che corrisponde all'ID passato, e ci inserisco il nuovo dizionario passato
                                                                        #!Deve essere completo, altrimenti i campi non presenti non rimangono invariati ma spariscono

        if modifica.matched_count == 0:     #Controlla quanti campi hanno "matchato" la richiesta, dovrebbe essere 1 e non di più
            self.set_status(404)
            self.write({"errore":"0 film/serie trovati con questo ID"})
            return 

        else:       #Altrimenti invio il nuovo documento modificato
            body["_id"] = id                    #Inserisco il campo id nel body per la rispota
            self.write(body)                    #Invio la risposta con le modifiche effettuate e l'ID
            return
    

    async def delete(self,id):
        if not ObjectId.is_valid(id):
            self.set_status(404)
            self.write({"errore":"Codice non valido"})
            return

        eliminazione = await media_collection.delete_one({"_id":ObjectId(id)})
        if eliminazione.deleted_count == 0:
            self.set_status(404)
            self.write({"errore":"nessun contenuto trovato con questo ID"})
            return

        else:
            self.set_status(204)        #Eliminazione avvenuta con successo, non permette di inviare un body in risposta
            return

def make_app():
    return tornado.web.Application([
        (r"/media", MediaHandler),          #endpoint per le richieste a /media *(possono essere passate informazioni da query)
        (r"/media/([0-9a-fA-F]{24})", MediaHandler_id)  #endopoint per richieste a /media/id_contenuto, l'ID viene passato al metodo di questo MediaHandler
    ])


async def main():
    app = make_app()
    app.listen(8888)            #Servizio che ascolta sulla porta 8888 del client
    print("Server avviato su http://localhost:8888/media")      #Raggiungibile solo dall'interno, da localhost, loopback
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer arrestato.")
    except Exception as e:
        print(f"Errore critico: {e}")