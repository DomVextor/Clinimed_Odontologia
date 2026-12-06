# Dados institucionais

Edite `clinica.json` ao alterar dados públicos, horários ou as informações do profissional. O endereço de atendimento referencia o endereço cadastral quando os dois coincidem. Use um objeto de endereço próprio para o atendimento quando forem diferentes. Preencha `responsavelTecnica` com o nome, a profissão e o registro depois de verificar o vínculo com a clínica no CRO-SP. Só inclua especialidades registradas na identificação profissional após conferência do registro.

Execute na raiz do projeto:

```sh
python3 _site/sincronizar.py
python3 _site/sincronizar.py --check
```

O script atualiza o rodapé, os blocos institucionais marcados nos HTML, a identificação para os mecanismos de busca e o sitemap. Os HTML resultantes devem entrar no mesmo commit. A Vercel continua servindo arquivos estáticos. Os dados e links permanecem disponíveis com JavaScript desativado.
