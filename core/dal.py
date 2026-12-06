import json
import os
import datetime


def delete_record(current_data, object, file_path, primary_key="id"):

    deleted_record = False
    for i, record in enumerate(current_data):
        if record[primary_key] == object[primary_key]:
            current_data.pop(i)
            deleted_record = True
            break

    if deleted_record:

        new_list = json.dumps(current_data)

        with open(file_path, "w") as uw:
            uw.write(new_list)

    return deleted_record


def update_entity(current_data, updated_object, file_path, primary_key="id"):
    updated_record = False
    for i, entity in enumerate(current_data):
        if updated_object[primary_key] == entity[primary_key]:
            current_data[i] = updated_object
            current_data[i]["update_date"] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            updated_record = True
            break

    if updated_record:
        new_list = json.dumps(current_data)

        with open(file_path, "w") as uw:
            uw.write(new_list)

    return updated_record


#key_value_pairs = [{key_name, key_value}]
def create_entity_if_not_exists(current_data, key_value_pairs, file_path, user_id=0, primary_key="id"):

    new_id = 0
    if len(current_data) > 0:
        # Sort current data by Id Desc
        current_data.sort(key=lambda x: x["id"], reverse=True)
        for record in current_data:
            # Set new Id to highest id + 1
            if new_id == 0:
                new_id = record["id"] + 1
            # Check key is different. If primary key == "", check if any value is different
            if primary_key != "" and record[primary_key] == key_value_pairs[primary_key]:
                return False
            else:
                record_exists = True
                for key, value in key_value_pairs.items():
                    if record[key] != value:
                        record_exists = False
                if record_exists:
                    return False
        new_record = {"id": new_id, "created_date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        for key, value in key_value_pairs.items():
            new_record[key] = value
        if user_id != 0:
            new_record["user_id"] = user_id
        current_data.insert(len(current_data), new_record)
        current_data.sort(key=lambda x: x["id"])
        new_list = json.dumps(current_data)
    else:
        # If no data exists, we assume record is being created
        new_record = {"id": 1}
        for key, value in key_value_pairs.items():
            new_record[key] = value
        if user_id != 0:
            new_record["user_id"] = user_id
        new_list = json.dumps([new_record])

    with open(file_path, "w") as uw:
        uw.write(new_list)

    return True


def get_file_data(file_path, user_id=0, projectname=""):

    os.makedirs("data", exist_ok=True)

    try:
        file = open(file_path, 'r+')
    except FileNotFoundError:
        file = open(file_path, 'w+')

    with file as u:
        data = u.read()
        if data:
            json_data = json.loads(data)
            if user_id != 0:
                json_data = [p for p in json_data if p['user_id'] == user_id]
            if projectname != "":
                json_data = [o for o in json_data if o['projectname'] == projectname]
            return json_data

    return json.loads("[]")
