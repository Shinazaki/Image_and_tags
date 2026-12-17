def test_post_invalid_email(client):
    response=client.post(
        "/auth/register",
        json= {"username": "Aglay","name": "Agl","surname": "Radik", "email": "@example.com","password": "23454332"
      }
    )
    assert response.status_code==422
def test_post_invalid_email2(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglay","name": "Agl","surname": "Radik","email": "polinkawzwewewewerwerk@example.com","password": "23454332"
       }
    )
    assert response.status_code==422
def test_post_invalid_email2(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglay","name": "Agl","surname": "Radik","email": "polinkawzwewewewerwer@example.com","password": "23454332"
       }
    )
    assert response.status_code==201
def test_post_invalid_username(client):
    response=client.post(
        "/auth/register",
        json={"username": "Ag","name": "Agl","surname": "Radik","email": "polinkawzwewewewerwer@example.com","password": "23454332"
       }
    )
    assert response.status_code==422
def test_post_invalid_username(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","name": "Agl","surname": "Radik","email": "polinkawzwewewewerwer@example.com","password": "23454332"
       }
    )
    assert response.status_code==422
def test_post_invalid_name(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglay1","name": "Ag","surname": "Radik","email": "rct.polinka@example.com","password": "23454332"
       }
    )
    assert response.status_code==422
def test_post_invalid_surname(client):
    response=client.post(
        "/auth/register",
        json={"username": "Aglay2","name": "Agl","surname": "Ra","email": "rct.polinkaw@example.com","password": "23454332"
       }
    )
    assert response.status_code==422

    
    
    


    
    

                         