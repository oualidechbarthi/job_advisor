import joblib  # Tool to open the saved model
from compare import compare  # Our comparison function

model = joblib.load("model.joblib")  # Open your trained model

cv = "Technicien spécialisé Bac+2. Compétences : Linux, Windows Server, réseaux, support, Python. Langues : français, anglais."  # A small example CV

result = compare(  # Compare the CV with a first offer
    model, cv,  # The model and the CV
    1,  # The years of experience
    "Technicien Helpdesk",  # Title of the offer
    "Bac+2 en informatique, 2 ans d'expérience. Maîtrise de Windows, Active Directory, réseaux. Français courant.",  # Description
)
print(result["score"], result["decision"])  # Show the score and decision of the first offer
print(*result["reasons"], sep="\n")  # Show one reason per line

result = compare(  # Compare the same CV with a very different offer
    model, cv,  # The same model and CV
    1,  # The same person
    "Comptable senior",  # Title of the offer
    "Bac+5 en finance, 5 ans d'expérience. Maîtrise de Excel et anglais.",  # Description
)
print(result["score"], result["decision"])  # Show the score and decision of the second offer
print(*result["reasons"], sep="\n")  # Show one reason per line
