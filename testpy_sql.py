import pyodbc
import pandas as pd
import os
import modin.pandas
import datacompy
from pathlib import Path
from sqlalchemy import create_engine
from dotenv import load_dotenv
import urllib.parse
import csv
import chardet
import sqlite3
import sqlalchemy

import modin.pandas as pd

import testpy_bigquery_gera_csv

from datetime import datetime

## Problemas de Codificacao na Comparacao de CSVs
class CharacterReplacingReader:
    def __init__(self, file_obj, old_char, new_char, encoding='cp1252'):
        self.file_obj = file_obj
        self.old_char = old_char
        self.new_char = new_char
        self.encoding = encoding

    def __iter__(self):
        return self

    def __next__(self):
        line_bytes = next(self.file_obj)
        #line_str = line_bytes.decode(self.encoding, errors='replace') # Use replace to avoid errors
        replaced_line = line_bytes.replace(self.old_char, self.new_char)
        #replaced_line = line_str.replace(self.old_char.decode(self.encoding, errors='replace'), self.new_char)
        return replaced_line

def main():
    load_dotenv()
    directory = os.path.dirname(os.path.realpath(__file__))   

    os.environ["MODIN_ENGINE"]="dask"

    # COLETA ENV #
    lVarSys = True if os.environ.get(os.environ["PWD"]) is not None else False
    pasta = os.environ["ISSUE"]
    pipeline = os.environ["PIPE"]
    _carol = True if os.environ["COMPARBQ"] == "S" else False
    pk_pipe = os.environ["PK"]
    pkBq = "" if not _carol else os.environ["PKBQ"]
    _driver = os.environ["DRIVERDB"]
    _server = os.environ["SERVERDB"]
    _port = os.environ["PORTDB"]
    _db = os.environ["DATABASE"]
    _uid = os.environ["UID"]
    _export_sql = os.environ["EXPORT_SQL"]
    _dsn = True if os.environ["DSN"] == 'S' else False
    _dsn_name = os.environ["DSN_NAME"]
    _psswdb_pre_ = (os.environ[os.environ["PWD"]] if lVarSys else os.environ["PWD"]).replace("__", "&&")
    _parser_dns = _psswdb_pre_ #urllib.parse.quote_plus(_psswdb_pre_)
    _psswdb = "{" + (_psswdb_pre_ if _dsn == False else _parser_dns) + "}"
    _qtdDemoMax = int(os.environ["QTDDEMOMAX"])
    _multiEvComum = int(os.environ["MULTIEVCOMUM"])
    _max_csv = int(os.environ["EXPORT_MAX_LINE_CSV"])
    _comp_pk_composta = os.environ["COMPARACOMPOSTA"] == "S"
    _cab_comum = False
    _cab_old = False
    _cab_new = False
    _preProc = os.environ["PREPROCCESS"] == "S"
    _applyTrim = os.environ["APLTRIM"] == "S"
    script_fim = os.environ["PROCFINAL"]
    conexao_bq = "CAROLUSER=" + os.environ.get("CAROLUSER") + ";CAROLPWD=#" + ";CAROLTENANT=" + os.environ.get("CAROLTENANT") + ";CAROLORGANIZATION=" + os.environ.get("CAROLORGANIZATION") + ";CAROLCONNECTORID=" + os.environ.get("CAROLCONNECTORID") + ";CAROLAPPNAME=" + os.environ.get("CAROLAPPNAME") + ";CAROLORGANIZATION=" + os.environ.get("CAROLORGANIZATION") + ";CAROLMDMTENID=" + os.environ.get("CAROLMDMTENANTID")

    ## COLETA PARIDADE F7N
    _paridade = [
        {"SQL": os.environ["SQL01F7N"], "BQCarol": os.environ["BQ01MB"]},
        {"SQL": os.environ["SQL02F7N"], "BQCarol": os.environ["BQ02MB"]},
        {"SQL": os.environ["SQL03F7N"], "BQCarol": os.environ["BQ03MB"]},
        {"SQL": os.environ["SQL04F7N"], "BQCarol": os.environ["BQ04MB"]},
        {"SQL": os.environ["SQL05F7N"], "BQCarol": os.environ["BQ05MB"]},
        {"SQL": os.environ["SQL06F7N"], "BQCarol": os.environ["BQ06MB"]},
        {"SQL": os.environ["SQL07F7N"], "BQCarol": os.environ["BQ07MB"]},
        {"SQL": os.environ["SQL08F7N"], "BQCarol": os.environ["BQ08MB"]},
        {"SQL": os.environ["SQL09F7N"], "BQCarol": os.environ["BQ09MB"]},
        {"SQL": os.environ["SQL10F7N"], "BQCarol": os.environ["BQ10MB"]},
        {"SQL": os.environ["SQL11F7N"], "BQCarol": os.environ["BQ11MB"]},
        {"SQL": os.environ["SQL12F7N"], "BQCarol": os.environ["BQ12MB"]},
        {"SQL": os.environ["SQL13F7N"], "BQCarol": os.environ["BQ13MB"]},
        {"SQL": os.environ["SQL14F7N"], "BQCarol": os.environ["BQ14MB"]},
        {"SQL": os.environ["SQL15F7N"], "BQCarol": os.environ["BQ15MB"]},
        {"SQL": os.environ["SQL16F7N"], "BQCarol": os.environ["BQ16MB"]},
        {"SQL": os.environ["SQL17F7N"], "BQCarol": os.environ["BQ17MB"]},
        {"SQL": os.environ["SQL18F7N"], "BQCarol": os.environ["BQ18MB"]},
        {"SQL": os.environ["SQL19F7N"], "BQCarol": os.environ["BQ19MB"]},
        {"SQL": os.environ["SQL20F7N"], "BQCarol": os.environ["BQ20MB"]},
        {"SQL": os.environ["SQL21F7N"], "BQCarol": os.environ["BQ21MB"]},
        {"SQL": os.environ["SQL22F7N"], "BQCarol": os.environ["BQ22MB"]},
        {"SQL": os.environ["SQL23F7N"], "BQCarol": os.environ["BQ23MB"]},
        {"SQL": os.environ["SQL24F7N"], "BQCarol": os.environ["BQ24MB"]},
        {"SQL": os.environ["SQL25F7N"], "BQCarol": os.environ["BQ25MB"]},
        {"SQL": os.environ["SQL26F7N"], "BQCarol": os.environ["BQ26MB"]},
        {"SQL": os.environ["SQL27F7N"], "BQCarol": os.environ["BQ27MB"]},
        {"SQL": os.environ["SQL28F7N"], "BQCarol": os.environ["BQ28MB"]},
        {"SQL": os.environ["SQL29F7N"], "BQCarol": os.environ["BQ29MB"]},
        {"SQL": os.environ["SQL01F7I"], "BQCarol": os.environ["BQ01CC"]},
        {"SQL": os.environ["SQL02F7I"], "BQCarol": os.environ["BQ02CC"]},
        {"SQL": os.environ["SQL03F7I"], "BQCarol": os.environ["BQ03CC"]},
        {"SQL": os.environ["SQL04F7I"], "BQCarol": os.environ["BQ04CC"]},
        {"SQL": os.environ["SQL05F7I"], "BQCarol": os.environ["BQ05CC"]},
        {"SQL": os.environ["SQL06F7I"], "BQCarol": os.environ["BQ06CC"]},
        {"SQL": os.environ["SQL07F7I"], "BQCarol": os.environ["BQ07CC"]},
        {"SQL": os.environ["SQL08F7I"], "BQCarol": os.environ["BQ08CC"]},
        {"SQL": os.environ["SQL09F7I"], "BQCarol": os.environ["BQ09CC"]},
        {"SQL": os.environ["SQL10F7I"], "BQCarol": os.environ["BQ10CC"]},
        {"SQL": os.environ["SQL11F7I"], "BQCarol": os.environ["BQ11CC"]},
        {"SQL": os.environ["SQL12F7I"], "BQCarol": os.environ["BQ12CC"]},
        {"SQL": os.environ["SQL13F7I"], "BQCarol": os.environ["BQ13CC"]},
        {"SQL": os.environ["SQL14F7I"], "BQCarol": os.environ["BQ14CC"]},
        {"SQL": os.environ["SQL15F7I"], "BQCarol": os.environ["BQ15CC"]},
        {"SQL": os.environ["SQL16F7I"], "BQCarol": os.environ["BQ16CC"]},
        {"SQL": os.environ["SQL17F7I"], "BQCarol": os.environ["BQ17CC"]},
        {"SQL": os.environ["SQL18F7I"], "BQCarol": os.environ["BQ18CC"]},
        {"SQL": os.environ["SQL19F7I"], "BQCarol": os.environ["BQ19CC"]},
        {"SQL": os.environ["SQL20F7I"], "BQCarol": os.environ["BQ20CC"]},
        {"SQL": os.environ["SQL21F7I"], "BQCarol": os.environ["BQ21CC"]},
        {"SQL": os.environ["SQL22F7I"], "BQCarol": os.environ["BQ22CC"]},
        {"SQL": os.environ["SQL23F7I"], "BQCarol": os.environ["BQ23CC"]},
        {"SQL": os.environ["SQL24F7I"], "BQCarol": os.environ["BQ24CC"]},
        {"SQL": os.environ["SQL25F7I"], "BQCarol": os.environ["BQ25CC"]},
        {"SQL": os.environ["SQL26F7I"], "BQCarol": os.environ["BQ26CC"]},
        {"SQL": os.environ["SQL27F7I"], "BQCarol": os.environ["BQ27CC"]},
        {"SQL": os.environ["SQL28F7I"], "BQCarol": os.environ["BQ28CC"]},
        {"SQL": os.environ["SQL29F7I"], "BQCarol": os.environ["BQ29CC"]},
        {"SQL": os.environ["SQL30F7I"], "BQCarol": os.environ["BQ30CC"]},
        {"SQL": os.environ["SQL31F7I"], "BQCarol": os.environ["BQ31CC"]},
        {"SQL": os.environ["SQL32F7I"], "BQCarol": os.environ["BQ32CC"]},
        {"SQL": os.environ["SQL33F7I"], "BQCarol": os.environ["BQ33CC"]},
        {"SQL": os.environ["SQL34F7I"], "BQCarol": os.environ["BQ34CC"]},
        {"SQL": os.environ["SQL35F7I"], "BQCarol": os.environ["BQ35CC"]},
        {"SQL": os.environ["SQL36F7I"], "BQCarol": os.environ["BQ36CC"]},
        {"SQL": os.environ["SQL37F7I"], "BQCarol": os.environ["BQ37CC"]},
        {"SQL": os.environ["SQL38F7I"], "BQCarol": os.environ["BQ38CC"]},
        {"SQL": os.environ["SQL39F7I"], "BQCarol": os.environ["BQ39CC"]},
        {"SQL": os.environ["SQL40F7I"], "BQCarol": os.environ["BQ40CC"]},
        {"SQL": os.environ["SQL41F7I"], "BQCarol": os.environ["BQ41CC"]},
        {"SQL": os.environ["SQL42F7I"], "BQCarol": os.environ["BQ42CC"]},
        {"SQL": os.environ["SQL43F7I"], "BQCarol": os.environ["BQ43CC"]},
        {"SQL": os.environ["SQL44F7I"], "BQCarol": os.environ["BQ44CC"]},
        {"SQL": os.environ["SQL45F7I"], "BQCarol": os.environ["BQ45CC"]},
        {"SQL": os.environ["SQL46F7I"], "BQCarol": os.environ["BQ46CC"]},
        {"SQL": os.environ["SQL47F7I"], "BQCarol": os.environ["BQ47CC"]},
        {"SQL": os.environ["SQL48F7I"], "BQCarol": os.environ["BQ48CC"]},
        {"SQL": os.environ["SQL49F7I"], "BQCarol": os.environ["BQ49CC"]},
        {"SQL": os.environ["SQL50F7I"], "BQCarol": os.environ["BQ50CC"]},
        {"SQL": os.environ["SQL51F7I"], "BQCarol": os.environ["BQ51CC"]},
        {"SQL": os.environ["SQL52F7I"], "BQCarol": os.environ["BQ52CC"]},
        {"SQL": os.environ["SQL53F7I"], "BQCarol": os.environ["BQ53CC"]},
        {"SQL": os.environ["SQL54F7I"], "BQCarol": os.environ["BQ54CC"]},
        {"SQL": os.environ["SQL55F7I"], "BQCarol": os.environ["BQ55CC"]},
        {"SQL": os.environ["SQL56F7I"], "BQCarol": os.environ["BQ56CC"]},
        {"SQL": os.environ["SQL57F7I"], "BQCarol": os.environ["BQ57CC"]},
        {"SQL": os.environ["SQL58F7I"], "BQCarol": os.environ["BQ58CC"]}
    ]

    #LIMITAR PARA NAO USAR MUITA CPU
    if _qtdDemoMax >= 50: # LIMITA DEMONSTRACOES DE LINHAS INEXISTENTES ENTRE CSVS
        _qtdDemoMax = 50

    if _multiEvComum >= 20: # LIMITA MULTIPLICACAO DE EVIDENCIA DIFERENCAS DE COLUNAS
        _multiEvComum = 20

    if _max_csv >= 5000: # LIMITA EXPORTACAO CSV, POIS PODE CAUSAR LENTIDAO
        _max_csv = 5000

    now = datetime.now()
    hr = now.strftime('%Y-%m-%d %H:%M:%S')
    list_pk = []
    hr = datetime.now().strftime("%Y-%m-%d_%Hh%Mm%Ss")
    caminho_arquivo_log = os.path.join(directory, pasta, 'csv', 'teste_' + hr.replace(':', '_') + '_log_' + pipeline + '.txt')
    conexao_str = "DRIVER=" + _driver + ";" + (("SERVER=" + _server + ";" + "DATABASE=" + _db) if not _dsn else ("DSN=" + _dsn_name)) + ";" + "UID=" + _uid + ";" + "PWD=" + _psswdb + ";"  
    grava_log(caminho_arquivo_log, '\n'+conexao_str.split("PWD")[0]+"PWD=#;")


    #cursor = conexao.cursor()
    caminho_arquivo_csv_old = os.path.join(directory, pasta, 'csv', 'teste_' + hr.replace(':', '_') + '_old_' + pipeline + '.csv')
    caminho_arquivo_csv_new = os.path.join(directory, pasta, 'csv', 'teste_' + hr.replace(':', '_') + '_new_' + pipeline + '.csv')
    caminho_arquivo_qry_old = os.path.join(directory, pasta, 'old', 'old_' + pipeline.lower() + '.sql')
    caminho_arquivo_qry_new = os.path.join(directory, pasta, 'new', pipeline + '.sql')
    caminho_arquivo_qry_bq = ""
    caminho_arquivo_csv_bq = ""

    if _carol:
        caminho_arquivo_qry_bq = os.path.join(directory, pasta, 'bqCarol', pipeline.lower() + '.csql')
        caminho_arquivo_csv_bq = caminho_arquivo_csv_bq = os.path.join(directory, pasta, 'csv', 'teste_' + hr + '_bqCarol_' + pipeline.lower() + '.csv')

    # Lê o script SQL do arquivo
    #with open(caminho_arquivo_qry_old, 'r') as arquivo_sql:
    if not _carol:
        script_sql = '--old\n' + pk_pipe + '\n\n' + open_file_ret_string(caminho_arquivo_qry_old)

    if not _preProc:
        script_sql = prepareSQLforTst(script_sql, True, directory, pasta, pipeline, hr.replace(':', '_'), _driver, _export_sql, pk_pipe.split("--pk:")[1].split("]")[0])
    script_fim = prepareSQLforTst(script_fim, False, directory, pasta, pipeline, hr.replace(':', '_'), _driver, _export_sql, pk_pipe.split("--pk:")[1].split("]")[0])

    list_pk = _get_crosswalk_fields(pk_pipe)
    if _carol:
        if pkBq == "":
            pkBq = _get_crosswalk_fields("", _carol, open_file_ret_string(caminho_arquivo_qry_bq))
        else:
            list_pkBq = _get_crosswalk_fields(pkBq)


    if not _carol:
        grava_log(caminho_arquivo_log, "\nRunning SQL for OLD data at "+ hr + '...')

    # Executa o script SQL
    #cursor.execute(script_sql)
    engine = create_engine(f'mssql+pyodbc:///?odbc_connect={conexao_str}')

    ### NOT WORKING ### A maioria das libs não deixa inserir DML, DDL, DQL na mesma execucao
    if _preProc and not _carol and False:
        with engine.connect() as connPreProc:
            connPreProc.execute(sqlalchemy.text(script_sql))
    ### NOT WORKING ###

    if not _carol:
        #df_old = pd.read_sql(script_sql, engine)
        df_old = pd.read_sql_query(script_sql if not _preProc else script_fim, engine)

        #ORDER
        colunas_restantes = [coluna for coluna in df_old.columns if coluna not in list_pk]
        df_old = df_old[list_pk + colunas_restantes]

        ## Salva o DataFrame em um arquivo CSV
        if len(df_old) <= _max_csv:
            df_old.fillna("")
            df_old.to_csv(caminho_arquivo_csv_old, float_format='%.2f', index=False, sep = ',')
        else:
            #grava_log(caminho_arquivo_log, f"CSV OLD Contém mais de {_max_csv} linhas, limitamos a {_max_csv}")
            df_old.fillna("")
            #df_old[:_max_csv].to_csv(caminho_arquivo_csv_old, float_format='%.2f', index=False, sep = ',')
            df_old.to_csv(caminho_arquivo_csv_old, float_format='%.2f', index=False, sep = ',') ## gives a shit for CPU!!!
            grava_log(caminho_arquivo_log, "\nCSV OLD GERADO AS " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    else:
        qtd_Linhas_bq = testpy_bigquery_gera_csv.main(hr)
        grava_log(caminho_arquivo_log, "\nCSV BQ GERADO AS " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    script_sql = '--new\n' + pk_pipe + '\n\n' + open_file_ret_string(caminho_arquivo_qry_new)
    if not _preProc:
        script_sql = prepareSQLforTst(script_sql, False, directory, pasta, pipeline, hr.replace(':', '_'), _driver, _export_sql, pk_pipe.split("--pk:")[1].split("]")[0])
    grava_log(caminho_arquivo_log, "\nRunning SQL for NEW data at "+ hr + '..._')
    # Executa o script SQL
    #cursor.execute(script_sql)
    #df_new = pd.read_sql(script_sql, engine)

    ### NOT WORKING ### A maioria das libs não deixa inserir DML, DDL, DQL na mesma execucao
    if _preProc and False:
        with engine.connect() as connPreProc:
            connPreProc.execute(statement=sqlalchemy.text(script_sql))
    ### NOT WORKING ###

    df_new = pd.read_sql_query(script_sql if not _preProc else script_fim, engine)

    ### NOT WORKING ###
    #createPKCompInDFSQL(df_new, _paridade)
    ### NOT WORKING ###

    #ORDER
    colunas_restantes = [coluna for coluna in df_new.columns if coluna not in list_pk]
    df_new = df_new[list_pk + colunas_restantes]

    ### TRIM EM DF ### LENTIDÃO ### OUTRA SUGESTAO TRIM NO SELECT DA F7XCOPY ###
    if _applyTrim:
        for col in df_new:
            if df_new[col].dtype == 'object':
                df_new[col] = df_new[col].str.strip() ## TRIM em cada coluna
                df_new[col] = df_new[col].str.split(',') ## delimitador
                df_new[col] = df_new[col].apply(lambda x: x[0] if isinstance(x, list) and len(x) > 0 else x) ## remove colchetes(lista)


    ## Salva o DataFrame em um arquivo CSV
    if len(df_new) <= _max_csv:
        df_new.fillna("")
        df_new.to_csv(caminho_arquivo_csv_new, float_format='%.2f', index=False, sep = ',')
    else:
        #grava_log(caminho_arquivo_log, f"CSV NEW Contém mais de {_max_csv} linhas, limitamos a {_max_csv}")
        df_new.fillna("")
        #df_new[:_max_csv].to_csv(caminho_arquivo_csv_new, float_format='%.2f', index=False, sep = ',')
        df_new.to_csv(caminho_arquivo_csv_new, float_format='%.2f', index=False, sep = ',') ## gives a shit for CPU!!!

    if not _carol:
        grava_log(caminho_arquivo_log, "\nCSV NEW GERADO AS " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    else:
        grava_log(caminho_arquivo_log, "\nCSV SQL GERADO AS " + datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

    list_pk = _get_crosswalk_fields(pk_pipe)

    if not _carol: 
        analise_comum, analise_old, analise_new, only_old, only_new, _qtd_colunas_comum, qtdIndCarol = _comparar_csvs_indice_composto(caminho_arquivo_csv_old, caminho_arquivo_csv_new, list_pk)
    else:
        analise_comum, analise_old, analise_new, only_old, only_new, _qtd_colunas_comum, qtdIndCarol = _comparar_csvs_indice_composto(caminho_arquivo_csv_new, caminho_arquivo_csv_bq, list_pk, list_pkBq, _carol=_carol)

    grava_log(caminho_arquivo_log, "\n\t\t\t################################### INICIO ###################################")
    grava_log(caminho_arquivo_log, "\nConexao" + conexao_str.split("PWD")[0]+"PWD=#;")
    if not _carol:
        grava_log(caminho_arquivo_log, "\nINDICE = " + pk_pipe.split("--pk:")[1].split("]")[0])
    else:
        grava_log(caminho_arquivo_log, "\nConexao BQ" + conexao_bq)
        grava_log(caminho_arquivo_log, "\n\nINDICE SQL = " + pk_pipe.split("--pk:")[1].split("]")[0])
        grava_log(caminho_arquivo_log, "\nINDICE BQ = " + pkBq.split("--pk:")[1].split("]")[0])

    if len(analise_comum) > 0:
        cnt_dif = _qtdDemoMax * _multiEvComum
        for diff in analise_comum:
            if cnt_dif > 0:
                if _cab_comum == False and ((cnt_dif == _qtdDemoMax * _multiEvComum) or (cnt_dif == len(analise_comum))):
                    grava_log(caminho_arquivo_log, "\n\n\n\t\t\t###################################")
                    grava_log(caminho_arquivo_log, "\n\t\t\t##### ANALISE INDICE EM COMUM #####")
                    grava_log(caminho_arquivo_log, "\n\t\t\t###################################\n\n\n")
                    _cab_comum = True
                grava_log(caminho_arquivo_log, f"\nÍndice: {diff['indice']}, Coluna: {diff['coluna']} - \t\tValor ANTIGO: {diff['valor_consulta_old']}, \t\t\t Valor NOVO: {diff['valor_consulta_new']}")
                cnt_dif -= 1
            else:
                break
            
    if len(analise_old) > 0:
        cnt_dif = _qtdDemoMax
        for diff in analise_old:
            if cnt_dif > 0:
                if _cab_old == False and ((cnt_dif == _qtdDemoMax) or (cnt_dif == len(analise_old))):
                    grava_log(caminho_arquivo_log, "\n\n\n\t\t\t###################################")
                    grava_log(caminho_arquivo_log, "\n\t\t\t##### ANALISE INDICE OLD #####")
                    grava_log(caminho_arquivo_log, "\n\t\t\t###################################\n\n\n")
                    _cab_old = True
                #grava_log(caminho_arquivo_log, f"Índice: {diff['indice']}, Coluna: {diff['coluna']}, Valor OLD: {diff['valor_consulta_old']}")
                grava_log(caminho_arquivo_log, f"\nÍndice: {diff['indice']} existente apenas em OLD")
                grava_log(caminho_arquivo_log, f"\nLinha apenas na antiga: {diff['linha']}")
                grava_log(caminho_arquivo_log, "\n")
                cnt_dif -= 1
            else:
                break
            
    colunas_old = []
    if len(only_old) > 0:
        if _cab_old == False:
            grava_log(caminho_arquivo_log, "\n\n\n\t\t\t###################################")
            grava_log(caminho_arquivo_log, "\n\t\t\t##### ANALISE INDICE OLD #####")
            grava_log(caminho_arquivo_log, "\n\t\t\t###################################\n\n\n")
            _cab_old = True
        grava_log(caminho_arquivo_log, "\n\t\t\t###################################")
        grava_log(caminho_arquivo_log, "\nColunas existentes apenas em OLD:")
        for only in only_old:
            if only['coluna'] not in colunas_old:
                colunas_old.append(only['coluna'])
                grava_log(caminho_arquivo_log, f"\nNOME_COLUNA: {only['coluna']}")
    
    if len(analise_new) > 0:
        cnt_dif = _qtdDemoMax
        for diff in analise_new:
            if cnt_dif > 0:
                if _cab_new == False and ((cnt_dif == _qtdDemoMax) or (cnt_dif == len(analise_new))):
                    grava_log(caminho_arquivo_log, "\n\n\n\t\t\t###################################")
                    grava_log(caminho_arquivo_log, "\n\t\t\t##### ANALISE INDICE NEW #####")
                    grava_log(caminho_arquivo_log, "\n\t\t\t###################################\n\n\n")
                    _cab_new = True
                #grava_log(caminho_arquivo_log, f"Índice: {diff['indice']}, Coluna: {diff['coluna']}, Valor NEW: {diff['valor_consulta_new']}")
                grava_log(caminho_arquivo_log, f"\nÍndice: {diff['indice']} existente apenas em New")
                grava_log(caminho_arquivo_log, f"\nLinha apenas na nova: {diff['linha']}")
                grava_log(caminho_arquivo_log, "\n")
                cnt_dif -= 1
            else:
                break
            
            
    colunas_new = []
    if len(only_new) > 0:
        if _cab_new == False:
            grava_log(caminho_arquivo_log, "\n\n\n\t\t\t###################################")
            grava_log(caminho_arquivo_log, "\n\t\t\t##### ANALISE INDICE NEW #####")
            grava_log(caminho_arquivo_log, "\n\t\t\t###################################\n\n\n")
            _cab_new = True
        grava_log(caminho_arquivo_log, "\n\t\t\t###################################")
        grava_log(caminho_arquivo_log, "\nColunas existentes apenas em NEW:")
        for only in only_new:
            if only['coluna'] not in colunas_new:
                colunas_new.append(only['coluna'])
                grava_log(caminho_arquivo_log, f"\nNOME_COLUNA: {only['coluna']}")

    grava_log(caminho_arquivo_log, "\n\n\n#### ALGUNS DESTES RESUMOS SÓ SAO ALIMENTADOS QUANDO CHAVES EM COMUM SAO ENCONTRADAS: #####")
    if not _carol:
        #grava_log(caminho_arquivo_log, f"\n\n\nQuantidade de chaves(PKs) Em Comum(Analise sobre CSV Limitado):{_qtd_chaves_comum}")
        #grava_log(caminho_arquivo_log, f"Quantidade de Linhas(sem alteracao) Em Comum(Analise sobre CSV Limitado):{_qtd_linhas_comum}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Colunas Em Comum: {_qtd_colunas_comum}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Linhas em OLD: {len(df_old)}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Linhas em NEW: {len(df_new)}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Linhas SOMENTE OLD de acordo com PK(Analise sobre CSV Limitado): {len(analise_old)}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Linhas SOMENTE NEW de acordo com PK(Analise sobre CSV Limitado): {len(analise_new)}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Colunas SOMENTE OLD: {len(colunas_old)}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Colunas SOMENTE NEW: {len(colunas_new)}")
    else:
        grava_log(caminho_arquivo_log, f"\n\tQuantidade Chaves Encontradas em Comum entre BQ e SQL(Analise sobre CSV Limitado): {qtdIndCarol} ({pk_pipe.split("--pk:")[1].split("]")[0].strip()} e {pkBq.split("--pk:")[1].split("]")[0].strip()})")
        #grava_log(caminho_arquivo_log, f"\n\n\nQuantidade de chaves(PKs) Em Comum(Analise sobre CSV Limitado):{_qtd_chaves_comum}")
        #grava_log(caminho_arquivo_log, f"Quantidade de Linhas(sem alteracao) Em Comum(Analise sobre CSV Limitado):{_qtd_linhas_comum}")
        #grava_log(caminho_arquivo_log, f"\tQuantidade de Colunas Em Comum: {_qtd_colunas_comum}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Linhas em BQ: {qtd_Linhas_bq}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Linhas em SQL: {len(df_new)}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Linhas SOMENTE SQL de acordo com PK(Analise sobre CSV Limitado): {len(analise_old)}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Linhas SOMENTE BQ de acordo com PK(Analise sobre CSV Limitado): {len(analise_new)}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Colunas SOMENTE BQ: {len(colunas_new)}")
        grava_log(caminho_arquivo_log, f"\n\tQuantidade de Colunas SOMENTE SQL: {len(colunas_old)}")

        grava_log(caminho_arquivo_log, "\nLembrando que registros provindos da Carol são coletados em Stg e podem ser alimentadas por mais de uma base de Dados")

    grava_log(caminho_arquivo_log, "\n\t\t\t################################### FIM ###################################\n")
    
    ### NOT WORKING ###
    #if _comp_pk_composta and _carol and False:
    #    analise_comum, analise_old, analise_new, only_old, only_new, _qtd_colunas_comum, qtdIndCarol = _comparar_csvs_pk_composta(caminho_arquivo_csv_new, caminho_arquivo_csv_bq, list_pk, list_pkBq, _paridadeF7I)
    ### NO WORKING ###

    #_compare_datasets(df_new, df_old, pk)
    #compare = datacompy.Compare(df1=df_old, df2=df_new, join_columns="__hash__", df1_name="OLD", df2_name="NEW")

def prepareSQLforTst(script_sql: str, old: bool, directory: str, pasta:str, pipeline: str, hr: str, _driver: str, _export: str, order: str):

    _driver = _driver.replace('{', '')
    _driver = _driver.replace('}', '')

    if _driver == 'SQL Server':
        # IDEIA FAZER ALGO EQUIVALENTE A MSPARSE #
        script_sql.replace("IsNull", "COALESCE")
        #script_sql.replace("###", os.environ["EMPRESA"]+'0')
        #script_sql.replace("##CHECK_TRANSACTION_BEGIN @IN_TRANSACTION\\", "")
        #script_sql.replace("##CHECK_TRANSACTION_COMMIT", "")

        ### ORDENACAO ###
        script_sql = script_sql + " ORDER BY " + order

    caminho_arquivo_qry = os.path.join(directory,
                                       pasta,
                                       'old' if old else 'new',
                                       'sql_teste_' + hr + ('_old_' if old else '_new_') + pipeline + '.sql'
    )
    
    if _export == 'Y':
        f = open(caminho_arquivo_qry, 'w') 
        f.write(script_sql)
        f.close   

    return script_sql

def open_file_ret_string(file: str):
    with open(file, 'r') as arquivo_sql:
        string = arquivo_sql.read()
        return string

def _get_crosswalk_fields(template: str, _carol: bool = False, _bq: str = ""):
    qry = ""
    if _carol:
        qry = _bq
    else:
        qry = template
    
    for line in qry.splitlines():
        line = line.strip().replace(" ", "")

        if line.startswith("--pk:"):
            pk_def = line.replace("--pk:", "")
            pk_list = pk_def.split(",")
            return pk_list
    
    raise ValueError("Crosswalk definition is missing.")

def _compare_datasets(new: pd.DataFrame, old: pd.DataFrame, pk_list: list, totals: bool = False):
    if not new.empty:
        df1 = new

        if "mdmDeleted" in new.columns:
            print("Ignoring mdmDeleted for NEW data ...", end=" ")
            new["mdmDeleted"].fillna(False, inplace=True)
            df1 = new[new["mdmDeleted"]!=True]
            print(f"OK [{len(df1)}]")

        if not df1.empty:
            if len(pk_list) > 1:
                df1["__hash__"] = df1.apply(lambda x: '|'.join(map(str, tuple(x[pk_list]))), axis=1)
            else:
                df1["__hash__"] = df1[pk_list].sum(1)

    if not old.empty:
        df2 = old

        if "mdmDeleted" in old.columns:
            print("Ignoring mdmDeleted for OLD data ...", end=" ")
            old["mdmDeleted"].fillna(False, inplace=True)
            df2 = old[old["mdmDeleted"]!=True]
            print(f"OK [{len(df2)}]")

        if not df2.empty:
            if len(pk_list) > 1:
                df2["__hash__"] = df2.apply(lambda x: '|'.join(map(str, tuple(x[pk_list]))), axis=1)
            else:
                df2["__hash__"] = df2[pk_list].sum(1)

    if not df1.empty and not df2.empty and not totals:
        compare = datacompy.Compare(
            df1, df2, join_columns="__hash__", df1_name="NEW", df2_name="OLD"
        )
        return compare

    return None

def _comparar_csvs_indice_composto(antigo: str, novo: str, colunas_indice: list, pklistbq: list = [], _carol: bool = False):
    chaves_old = {}
    chaves_new = {}

    #solve_csv_char(antigo, novo)

    # Ler o primeiro arquivo CSV
    with open(antigo, 'r', encoding=discovery_unicode_csv(antigo)) as old: # 'ISO-8859-1'
        leitor_old = csv.DictReader(old, delimiter=',')
        for linha_old in leitor_old:
            key = tuple(linha_old[coluna_old] for coluna_old in colunas_indice)
            chaves_old[key] = linha_old

    # Ler o segundo arquivo CSV
    with open(novo, 'r', encoding=discovery_unicode_csv(novo)) as new: # 'ISO-8859-1'
        leitor_new = csv.DictReader(new, delimiter=',')
        for linha_new in leitor_new:
            if not _carol:
                key = tuple(linha_new[coluna_new] for coluna_new in colunas_indice)
            else:
                key = tuple(linha_new[coluna_new] for coluna_new in pklistbq)
            chaves_new[key] = linha_new

    analise_comum = []
    analise_old = []
    analise_new = []
    column_only_old = []
    column_only_new = []
    _qtd_colunas_comum = 0
    qtdIndicesComum = 0

    #### ANALISE COMUM ####
    # Comparar registros com base no indice

    ## OLD -> NEW

    key_commodity = set(chaves_old.keys()) & set(chaves_new.keys())
    
    ## Observa se há ao menos 1 registro em cada e olha a posicao 0 com os nomes das colunas
    #if len(chaves_old) > 1 and len(chaves_new) > 1:
    #   for coluna in chaves_old[0]:
    #       if coluna in chaves_new:
    #           _qtd_colunas_comum += 1

    if not _carol:
        coleta_qtd_comum = True
        for key in key_commodity:
            linha_old = chaves_old[key]
            linha_new = chaves_new[key]
            if coleta_qtd_comum == True and _qtd_colunas_comum >= 1:
                coleta_qtd_comum = False
            for coluna in linha_old:
                if coluna in linha_new:
                    if coleta_qtd_comum == True:
                        _qtd_colunas_comum += 1
                    if linha_old[coluna] != linha_new[coluna]:
                        analise_comum.append({
                            'indice': key,
                            'coluna': coluna,
                            'valor_consulta_old': linha_old[coluna],
                            'valor_consulta_new': linha_new[coluna]
                        })
                else:
                    column_only_old.append({
                        'indice': key,
                        'coluna': coluna,
                        'valor_somente_old': linha_old[coluna],
                    })

        ## NEW -> OLD
        key_commodity = set(chaves_old.keys()) & set(chaves_new.keys())
        for key in key_commodity:
            linha_old = chaves_old[key]
            linha_new = chaves_new[key]
            for coluna in linha_new:
                if coluna not in linha_old:
                    column_only_new.append({
                        'indice': key,
                        'coluna': coluna,
                        'valor_somente_new': linha_new[coluna],
                })
    else:
        qtdIndicesComum = len(key_commodity)
        if len(key_commodity) > 1:
            for coluna in linha_old:
                if coluna not in linha_new:
                    if len(column_only_old) > 0:
                        if coluna not in column_only_old:
                            column_only_old.append({
                                'indice': '-',
                                'coluna': coluna,
                                'valor_somente_old': '-'
                            })
                    else:
                        column_only_old.append({
                            'indice': '-',
                            'coluna': coluna,
                            'valor_somente_old': '-'
                        })

        if len(key_commodity) > 1:
            for coluna in linha_new:
                if coluna not in linha_old:
                    if len(column_only_new) > 0:
                        if coluna not in column_only_new:
                            column_only_new.append({
                                'indice': '-',
                                'coluna': coluna,
                                'valor_somente_new': '-'
                            })
                    else:
                        column_only_new.append({
                            'indice': '-',
                            'coluna': coluna,
                            'valor_somente_new': '-'
                        })

    
    #### ANALISE REGISTROS OLD ####
    # Comparar registros com base no índice composto
    key_only_old = set(chaves_old.keys()) - set(chaves_new.keys())
    key_deduplicated = []
    for key in key_only_old:
        if key not in key_deduplicated:
            key_deduplicated.append(key)
            linha_old = chaves_old[key]
            #for coluna in linha_old:
            analise_old.append({
                'indice': key,
                'linha': linha_old
            })


    #### ANALISE REGISTROS NEW ####
    # Comparar registros com base no índice composto
    key_only_new = set(chaves_new.keys()) - set(chaves_old.keys())
    key_deduplicated = []
    for key in key_only_new:
        if key not in key_deduplicated:
            key_deduplicated.append(key)
            linha_new = chaves_new[key]
            #for coluna in linha_new:
            analise_new.append({
                'indice': key,
                'linha': linha_new
            })
    

    return analise_comum, analise_old, analise_new, column_only_old, column_only_new, _qtd_colunas_comum, qtdIndicesComum

def discovery_unicode_csv(csv_file: str = ""):
    encoding = chardet
    with open(csv_file, 'rb') as f:
        rawdata = f.read()
        result = chardet.detect(rawdata)
        encoding = result['encoding']

    return encoding

def grava_log(folder_log: str = 'C:\\log\\', strpt: str = ''):
    if not strpt == "":
        with open(folder_log, 'a+', encoding='utf-8') as log:
            log.write(strpt)
            log.close()
        print(strpt)

def createPKCompInDFSQL(df_sql: pd, sqlpkcomp: dict = {}):
    if False:
        def avaliar_linha(linha):
            try:
                expressao = exp
                print("passo1" + expressao)
                for coluna in df_sql.columns:
                    print("passo2" + coluna)
                    print("passo3" + linha[coluna])
                    coluna = str(linha[coluna]) if pd.notnull(linha[coluna]) else ''
                    if pd.notnull(linha[coluna]):
                        print("passo5" + coluna)
                        print("passo6" + expressao)
                        expressao = expressao.replace(coluna, f"'{linha[coluna]}'")
                print("passo7" + expressao)
                print("passo8" + eval(expressao))
                return eval(expressao)
            except Exception as e:
                print(f"Erro ao avaliar a função macro: {e}")
                return None

        expressaoSQL = []
        expressaoBQ = []

        for expSql in sqlpkcomp:
            if not (expSql['BQCarol'] == "" or expSql['SQL'] == ""):
                expressaoSQL.append([expSql['BQCarol']])
                expressaoBQ.append([expSql['SQL']])

        try:
            # remover colunas que contem '.'
            rename_col = {}
            for coluna in df_sql.columns:
                if '.' in coluna:
                    rename_col[coluna] = coluna.replace('.', '_')
            df_sql = df_sql.rename(columns=rename_col)
        except FileNotFoundError:
            print(f"Erro: Arquivo não encontrado em {df_sql}")
        except Exception as e:
            print(f"Erro ao ler o arquivo CSV: {e}")

        cntPk = 0
        for exp in expressaoSQL:
            cntPk += 1
            try:
                df_sql["PKCOMPOSTA" + cntPk] = df_sql.apply(avaliar_linha, axis=0)
                print(f"PK indice {cntPk} criado para chave composta[{exp}]")
                df_sql.to_csv("C:\\workspaceAlecsandre\\testpy_sql\\pasta\\teste2.csv")
            except Exception as e:
                print(f"Erro={e}")

        return df_sql


# Problemas na comparacao de CSVs com Caracteres incorretos
def solve_csv_char(file_path_old: str = "", file_path_new: str = "", old_char:bytes = b'\x81', new_char: bytes = b'', encoding: str = 'cp1252', _carol: bool = False):
    if False:
        rows = []
        with open(file_path_old, 'rb') as file: # Open in binary mode
            replacing_reader = CharacterReplacingReader(file, old_char, new_char, encoding)
            csv_reader = csv.DictReader(replacing_reader)

        fieldnames = csv_reader.fieldnames
        with open(file_path_old, 'w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
            file.close()

        with open(file_path_new, 'rb') as file: # Open in binary mode
            replacing_reader = CharacterReplacingReader(file, old_char, new_char, encoding)
            csv_reader = csv.DictReader(replacing_reader)

        fieldnames = csv_reader.fieldnames
        with open(file_path_old, 'w', newline='', encoding='utf-8') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
            file.close()
            
if __name__ == "__main__":
    main()