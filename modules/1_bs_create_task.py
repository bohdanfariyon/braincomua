from load_django import *

def create_task(target_url):
    """Create a new parsing task for the given URL"""
    
    
    task, created = Task.objects.get_or_create(
        url=target_url,
    )
    
    if created:
        print(f"Task successfully added: {target_url}")
    else:
        print(f"This link already exists in the database. Current status:{task.status}")
if __name__ == "__main__":

    url_to_parse = "https://brain.com.ua/ukr/Mobilniy_telefon_Apple_iPhone_16_Pro_Max_256GB_Black_Titanium-p1145443.html"
    
    create_task(url_to_parse)