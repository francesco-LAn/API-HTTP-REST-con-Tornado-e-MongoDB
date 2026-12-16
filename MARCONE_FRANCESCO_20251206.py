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

        if min_rating: 
            if  1 <= min_rating <= 10:
                filtro_elementi["rating"] = {"$gte":int(min_rating)}            #Query con chiave rating corrisponde a : {"$gte":voto}  cerco i voti maggiori o uguali a quello
            else:
                self.set_status(404)    #!STATUS CODE ERROR 404
                pass

        richiesta = await media_collection.find(filtro_elementi,{"_id":0}).to_list()
        self.write({"richiesta":richiesta})

    async def post(self):
        pass


class MediaHandler_id(tornado.web.RequestHandler):

    async def get(self, id): #CASO della richieta di un dato preciso tramite ID
        if not ObjectId.is_valid(id):
            self.set_status(404)
            self.write({"errore": "studente non trovato"})

        studente = await media_collection.find_one({"_id": ObjectId(id)})
        if studente is None:
            self.set_status(404)
            self.write({"errore": "studente non trovato"})
            return

        studente["_id"] = id
        self.write(studente) 
        

    async def put(self):
            pass
    
    async def delete(self):
        pass

def make_app():
    return tornado.web.Application([
        (r"/media", MediaHandler),
        (r"/media/([0-9a-fA-F]{24})", MediaHandler_id)
    ])


async def main():
    app = make_app()
    app.listen(8888)
    print("Server avviato su http://localhost:8888/media")
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer arrestato.")
    except Exception as e:
        print(f"Errore critico: {e}")