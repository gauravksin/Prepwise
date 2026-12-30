def find_missing_fields(company:str, job_title:str, job_description:str,cv_file:object) ->list[str]:
    '''Return the labels of required fields that are empty.'''
    missing=[]
    if not company.strip():
        missing.append('Company Name')
    if not job_title.strip():
        missing.append('Job Title')
    if not job_description.strip():
        missing.append('Job Description')
    if cv_file is None:
        missing.append('CV file')
    return missing