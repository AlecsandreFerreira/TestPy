# pylint: disable=missing-module-docstring
# pylint: disable=missing-class-docstring
# pylint: disable=missing-function-docstring

#Exemplo para execução da comparação 
#O arquivo .ENV deve ficar na pasta onde se encontra a PIPELINE
#"""
#CAROLUSER=email@totvs.com.br
#CAROLPWD=SENHA
#CAROLORGANIZATION=totvstechfinstaging
#CAROLTENANT=tenant7df28e06fe874b7c9ad8f9b4f12833be
#CAROLCONNECTORID=903d0e3fc0e64ab78740346e2a6f7aad
#CAROLAPPNAME=painelprotheusstg
#
#No exemplo acima
#
#CAROLTENANT será execução da pipeline da pasta "PIPELINE".
#CAROLTENANT2 será execução da pipeline da pasta "PIPELINE\OLD".
#"""
#Devera ser criada na pasta da pipelines a pasta OLD para a execução da segunda conexão de tenant e pipeline.
#python compar.py -c PASTA_COM_AS_PIPELINE -s ARQUIVOPIPELINE -i
#Apos a execução de comparação serão criados na pasta os arquivo CSV teste_new e teste_old de comparação.
import argparse
import os
import re
import sys
import typing as T
from pathlib import Path

import datacompy
import datetime
import modin.pandas as pd
import warnings


import typing as T
from pathlib import Path

from dotenv import load_dotenv
from datetime import datetime
from google.api_core import exceptions
from google.cloud import bigquery
from google.oauth2.service_account import Credentials

import pycarol


PARSER = argparse.ArgumentParser()
PARSER.add_argument("-c", "--connector", type=str)
PARSER.add_argument("-s", "--sqlfile", type=str)
PARSER.add_argument("--verbose", "-v", action="count", default=0)
PARSER.add_argument("--dryrun", "-d", action="count", default=0)
PARSER.add_argument("--totals", "-t", action="count", default=0)
PARSER.add_argument("--itself", "-i", action="count", default=0)


def get_sql_template(file: str) -> str:
    if Path(file).exists():
        with open(file, 'r') as f:
            template = f.read()
            f.close()

            raw_template = r"{}".format(template)
            return raw_template
    raise ValueError(f"File not found [{Path(file).absolute()}].")
    return None


def apply_sql_template(template: str, params: dict):
    template_sub = re.sub(r"\{\{TENANT_DATASET\}\}", r"`{{ TENANT_DATASET | sqlsafe }}`", template)
    template_sub = re.sub(r"\{\{UDF_GLOBAL_DATASET\}\}", r"`labs-app-mdm-production.a_techfin`", template_sub)

    #jsql = JinjaSql(param_style="pyformat")
    #query = jsql.prepare_query(template_sub, params)

    query = template

    return query


def get_folder_content(folder_name: str) -> int:
    folder = Path(folder_name)
    if not (folder.exists() and folder.is_dir()):
        raise ValueError(f"Folder not found [{folder_name}].")

    env_file = folder / ".env"
    if not env_file.exists():
        raise ValueError("You have to set a .env file with tenant and connector id.")
    load_dotenv(env_file.absolute(), override=True)

    sql_files = list(folder.glob("*.*sql"))
    if not len(sql_files) > 0:
        raise ValueError(f"Files not found [{folder_name}/*.*sql].")

    return sql_files


def get_bq_results(sql: str, project: str = None, dataset: str = None, dry_run: bool = False, interactive: bool = False, service_account = None) -> pd.DataFrame:
    sa = Credentials.from_service_account_info(service_account) if not service_account == None else None
    bq = bigquery.Client(project=project, credentials=sa)

    priority = "BATCH" if not interactive else "INTERACTIVE"
    default_dataset = f"{project}.{dataset}"
    config = bigquery.QueryJobConfig(dry_run=dry_run, priority=priority, default_dataset=default_dataset)

    result = pd.DataFrame()
    try:
        result = (
            bq.query(sql, config)
            .result()
            .to_dataframe(
                create_bqstorage_client=True,
            )
        )
    except exceptions.ClientError:
        error = str(sys.exc_info()[1]).partition("\n")[0]
        print(error)

    return result

def get_environment():
    tenant_id = os.environ["CAROLTENANTID"] if ("CAROLTENANTID" in os.environ.keys()) else get_carol_tenantid()

    if not tenant_id:
        raise ValueError("Tenant ID is missing.")

    env_vars = {
        "project": f"carol-{tenant_id[0:20]}",
        "tenant": tenant_id,
    }

    return env_vars

def get_carol_credentials(lMsg):
    if all(env in os.environ.keys() for env in ["CAROLUSER","CAROLPWD","CAROLTENANT","CAROLORGANIZATION"]):
        lVarSys = True if os.environ.get(os.environ["CAROLPWD"]) is not None else False
        username = os.environ["CAROLUSER"] or None
        password = ((os.environ[os.environ["CAROLPWD"]] if lVarSys else os.environ["CAROLPWD"]) or None)
        tenant = os.environ["CAROLTENANT"] or None
        organization = os.environ["CAROLORGANIZATION"] or None
        connector_id = os.environ.get("CAROLCONNECTORID") or None
        carol_app = os.environ.get("CAROLAPPNAME") or None
        org_name = os.environ.get("CAROLORGANIZATION") or None
        if (lMsg):
            print("Connecting to Carol...")
            print(tenant)
            print(connector_id)
            print(carol_app)
            print(org_name)
            print("OK")
        carol_credentials = pycarol.PwdAuth(username, password)
        if connector_id is not None and carol_app is not None:
            carol = pycarol.Carol(
                auth=carol_credentials, organization=org_name, domain=tenant, connector_id=connector_id, app_name=carol_app
            )        
        else:
            carol = pycarol.Carol(tenant, auth=carol_credentials, verbose=False)
        
        return carol

    return None

def get_carol_tenantid():
    carol = get_carol_credentials(False)
    if carol:
        environment = carol.get_current()["env_id"]
        return environment

    return None

def get_carol_sa():
    carol = get_carol_credentials(True)
    if carol:
        carol_bq = pycarol.bigquery.TokenManager(carol)
        service_account = carol_bq.get_token().to_dict()["service_account"]
        return service_account
    
    return None

def get_crosswalk_fields(template: str):
    for line in template.splitlines():
        line = line.strip().replace(" ", "")

        if line.startswith("--pk:"):
            pk_def = line.replace("--pk:", "")
            pk_list = pk_def.split(",")
            return pk_list
    
    raise ValueError("Crosswalk definition is missing.")

def _compare_datasets(bqcarol: pd.DataFrame, _sql: pd.DataFrame, pk_list: list, totals: bool = False):
    if not bqcarol.empty:
        dfCarol = bqcarol

        if "mdmErrors" in bqcarol.columns: 
            bqcarol.drop('mdmErrors', axis='columns', inplace=True)

        if "mdmDeleted" in bqcarol.columns:
            print("Ignoring mdmDeleted for NEW data ...", end=" ")
            bqcarol["mdmDeleted"].fillna(False, inplace=True)
            dfCarol = bqcarol[bqcarol["mdmDeleted"]!=True]
            print(f"OK [{len(dfCarol)}]")

        if not dfCarol.empty:
            if len(pk_list) > 1:
                dfCarol["__hash__"] = dfCarol.apply(lambda x: '|'.join(map(str, tuple(x[pk_list]))), axis=1)
            else:
                dfCarol["__hash__"] = dfCarol[pk_list].sum(1)

    #if not dfCarol.empty and not dfSql.empty and not totals:
    #    compare = datacompy.Compare(
    #        dfCarol, dfSql, join_columns="__hash__", df1_name="NEW", df2_name="OLD"
    #        )
        compare = ''
        return compare

    return None


def _run_queries(bqCarol: str, ref_sql: str, config: dict = None, dryrun: bool = False, sql_file: str = "", pipeline:str = "", caminho_arquivo_csv_bq:str = "", _max_csv: int = 1000, list_pk: list = []) -> T.Tuple[pd.DataFrame, pd.DataFrame]:
    project1 = None
    dataset1 = None
    project2 = None
    dataset2 = None
    directory = os.path.dirname(os.path.realpath(__file__))    
    _applyTrim = os.environ["APLTRIM"] == "S"
    now = datetime.now()
    hr = now.strftime('%Y-%m-%d %H:%M:%S')
    remove_indice = False

    pasta = "C:\\Users\\a.santana\\AppData\\Local\\Temp\\carolina\\cache"
    #C:\Users\a.santana\AppData\Local\Temp\carolina\cache

    if os.path.exists(pasta):
        # Listar todos os arquivos na pasta
        for arquivo in os.listdir(pasta):
            caminho_completo = os.path.join(pasta, arquivo)
            # Verificar se é um arquivo (e não um diretório)
            if os.path.isfile(caminho_completo):
                # Excluir o arquivo
                os.remove(caminho_completo)

    if not config is None:
        project1 = config["project"]
        dataset1 = config["tenant"]

    sa = get_carol_sa()

    print("Running BQ for Carol data ...", end=" ")
    bqCarol = bqCarol.replace("--metadataNoId-v2--", "1234 as __mdmCounterForEntity ")
    # ORDER
    bqCarol = bqCarol + ("\n ORDER BY " + os.environ["PKBQ"].split("--pk:")[1].split("]")[0]) if not (os.environ["PKBQ"] == "") else ""
    results = get_bq_results(bqCarol, project1, dataset1, dry_run=dryrun, service_account=sa)
    print(f"OK [{len(results)}]")
    result_df = pd.DataFrame(results)
    qtd_Linhas_bq = len(result_df)

    colunas_restantes = [coluna for coluna in result_df.columns if coluna not in list_pk]

    result_df = result_df[list_pk + colunas_restantes]

    if remove_indice:
        result_df = result_df.drop(result_df.columns[[0]], axis=1)

    ### TRIM EM DF ### LENTIDÃO ### OUTRA SUGESTAO TRIM NO SELECT DA F7XCOPY ###
    if _applyTrim:
        for col in result_df:
            if result_df[col].dtype == 'object':
                result_df[col] = result_df[col].str.strip() ## TRIM em cada coluna
                result_df[col] = result_df[col].str.split(',') ## delimitador
                result_df[col] = result_df[col].apply(lambda x: x[0] if isinstance(x, list) and len(x) > 0 else x) ## remove colchetes(lista)
    
    for col in result_df.select_dtypes(include=['datetime64[ns]']):
        if result_df[col].dtype == 'datetime64[ns]':
            result_df[col] = result_df[col].dt.strftime('%Y-%m-%d %H:%M:%S') 
    if len(result_df) <= _max_csv:
        result_df.to_csv(caminho_arquivo_csv_bq, sep = ',', index=False)
    else:
        #result_df[:_max_csv].to_csv(caminho_arquivo_csv_bq, sep = ',', index=False)
        result_df.to_csv(caminho_arquivo_csv_bq, sep = ',', index=False) ## gives a shit for CPU!!!
    # MANIPULAR O DF

    # AQUI DEVE ADAPTAR O SQL e RODAR

    return results, ref_sql, qtd_Linhas_bq


def _prepare_queries(sql_file: str, config: dict, verbose: bool = False, itself: bool = False, pipeline:str = ""):

    data_model = ""
    with open(sql_file, 'r') as f:
        data_model = Path(sql_file).stem.lower().split("-")[0]


    params1 = {
        "TENANT_DATASET": f"{config['project']}.{config['tenant']}",
    }

    query = apply_sql_template(get_sql_template(sql_file), params1)
    query = re.sub(r"\.(VIEW_|TEMP_)", ".", query)
    if verbose:
        print(f"--> NEW ({sql_file}) ---\n{query}\n------------\n")

    ref_query = None
    if not itself:
        REF_TEMPLATE = r"""
        SELECT * EXCEPT(ranking) FROM (
            SELECT * EXCEPT(mdmcounterforentity__datetime__,mdmCounterForEntity,mdmStagingCounter,mdmId,mdmCreated,mdmLastUpdated,mdmTenantId,mdmEntityType,mdmSourceEntityNames,mdmCrosswalk,mdmStagingRecord,mdmApplicationIdMasterRecordId,mdmPreviousIds),
                ROW_NUMBER() OVER (PARTITION BY mdmId ORDER BY mdmCounterForEntity DESC) ranking
            FROM `{{ TENANT_DATASET | sqlsafe }}`.{{ table | sqlsafe }}
        ) WHERE ranking = 1
        """
        ref_query = apply_sql_template(REF_TEMPLATE, {**params1, "table": data_model})

    if verbose:
        print(f"--> BQCAROL ({sql_file}) ---\n{ref_query}\n------------\n")

    return query, ref_query


def _run_tests(sql_file: str, verbose: bool = False, dryrun: bool = False, totals: bool = False, itself: bool = False, caminho_arquivo_csv_bq: str = "", pipeline: str = "", _max_csv: int = 1000, list_pk:list = []):
    print(f"""------------------------------------------
        TESTING: {sql_file}
------------------------------------------""")

    config = get_environment()  

    query, ref_query = _prepare_queries(sql_file, config, verbose, itself, pipeline=pipeline)
    results, target, qtd_Linhas_bq = _run_queries(bqCarol=query, ref_sql=ref_query, config=config, dryrun=dryrun, sql_file=caminho_arquivo_csv_bq, pipeline=pipeline, caminho_arquivo_csv_bq=caminho_arquivo_csv_bq, _max_csv=_max_csv, list_pk=list_pk)
    return qtd_Linhas_bq



    #if (not dryrun) and (not results.empty and not target.empty):
    #    pk_list = get_crosswalk_fields(get_sql_template(sql_file))
    #    #comparison = _compare_datasets(results, target, pk_list, totals)

def _get_crosswalk_fields(qry: str):
    
    for line in qry.splitlines():
        line = line.strip().replace(" ", "")

        if line.startswith("--pk:"):
            pk_def = line.replace("--pk:", "")
            pk_list = pk_def.split(",")
            return pk_list

def main(hr:str = ""):
    load_dotenv()
    
    args = PARSER.parse_args()
    os.environ["MODIN_ENGINE"]="dask"
    warnings.filterwarnings("ignore")
    directory = os.path.dirname(os.path.realpath(__file__))   
    pasta = os.environ["ISSUE"]
    pipeline = os.environ["PIPE"]
    pkBq = "" if os.environ["PKBQ"] == "" else os.environ["PKBQ"]
    now = datetime.now()
    _max_csv = int(os.environ["EXPORT_MAX_LINE_CSV"])
    if hr == "":
        hr = now.strftime('%Y-%m-%d %H:%M:%S')
        hr = datetime.now().strftime("%Y-%m-%d_%Hh%Mm%Ss")
    #list_pk = []

    if pkBq == "":
        pkBq = _get_crosswalk_fields("")
    else:
        list_pkBq = _get_crosswalk_fields(pkBq)

    if _max_csv >= 5000: # LIMITA EXPORTACAO CSV, POIS PODE CAUSAR LENTIDAO
        _max_csv = 5000

    if True == True:
    #    files = get_folder_content(args.connector)
        caminho_arquivo_csv_bq = os.path.join(directory, pasta, 'csv', 'teste_' + hr + '_bqCarol_' + pipeline.lower() + '.csv')
        caminho_arquivo_qry_bq = os.path.join(directory, pasta, 'bqCarol', pipeline.lower() + '.csql')
        #print(f"Running tests for connector [{args.connector}].")
        #if args.sqlfile is not None:
        #if True == True:
            #files = [file for file in files if file.stem == args.sqlfile]
            #print(f"Running tests for pipeline [{args.sqlfile}].")
            #print(f"Running tests BQ for pipeline [{pipeline}].")

        verbose = True if args.verbose else False
        dryrun = True if args.dryrun else False
        totals = True if args.totals else False
        itself = True if args.itself else False

        qtd_Linhas_bq = _run_tests(caminho_arquivo_qry_bq, verbose, dryrun, totals, itself, caminho_arquivo_csv_bq, pipeline, _max_csv, list_pkBq)

        return qtd_Linhas_bq
    else:
        print("Nothing to do!")


if __name__ == "__main__":
    main()
