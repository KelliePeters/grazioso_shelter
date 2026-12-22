
from pymongo import MongoClient

class AnimalShelter(object):
    """ CRUD operations for a DB collection in MongoDB """

    def __init__(self, user, password, host, port, db, collection):
        # Connection Variables
        USER = user
        PASS = password
        HOST = host
        PORT = port
        DB = db
        COL = collection

        # Initialize Connection
        try:
            self.client = MongoClient('mongodb://%s:%s@%s:%d' % (USER,PASS,HOST,PORT))
            self.database = self.client['%s' % (DB)]
            self.collection = self.database['%s' % (COL)]
        except Exception as error:
            print("Error connecting to DB: ", self.database, " with error: ", error)

    def create(self, data) -> bool:
        """ Create a record in the collection """
        if data is not None:
            try:
                if '_id' in data:
                    del data['_id']
                self.database.animals.insert_one(data)  # data should be dictionary
            except Exception as error:
                return False
        else:
            raise Exception("Nothing to save, because data parameter is empty")
        return True

    def read(self, query_string={}):
        """ Read a record back from the DB based on the query_string """
        try:
            if query_string is not {}:
                results = self.database.animals.find(query_string)
            else:
                results = self.database.animals.find({})
            return results
        except Exception as error:
            print("Error: ", error)

    def update(self, query_string, record_changes):
        """ Update a record in the DB based on the query_string """
        try:
            updated_record_count = 0
            number_records = self.database.animals.count_documents(query_string)
            if number_records == 1:
                query_results = self.database.animals.update_one(query_string, record_changes)
                updated_record_count = query_results.modified_count
            elif number_records > 1:
                query_results = self.database.animals.update_many(query_string, record_changes)
                updated_record_count = query_results.modified_count
            else:
                print("Error: No records were found that match this query: {}".format(query_string))
            return updated_record_count
        except Exception as error:
            print("Error: ", error)

    def delete(self, query_filter):
        """ Delete a record in the DB based on the query_string """
        try:
            del_count = 0
            number_records = self.database.animals.count_documents(query_filter)
            if number_records == 1:
                del_results = self.database.animals.delete_one(query_filter)
                del_count = del_results.deleted_count
            elif number_records > 1:
                del_results = self.database.animals.delete_many(query_filter)
                del_count = del_results.deleted_count
            else:
                print("Error: No records were found that match this query: {}".format(query_filter))
            return del_count
        except Exception as error:
            print("Error: ", error)


