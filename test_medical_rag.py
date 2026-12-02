from medical_rag import retrieve_medical_information

question = input("Ask a medical question: ")

results = retrieve_medical_information(question)

if not results:

    print("\nNo external medical information was found.")
    print("Please try again later.")

else:

    print("\nExternal Medical Search Results:\n")

    for result in results:

        print("Title:", result["title"])
        print("Information:", result["content"])
        print("Source:", result["source"])
        print("Reference:", result["url"])
        print("-" * 60)