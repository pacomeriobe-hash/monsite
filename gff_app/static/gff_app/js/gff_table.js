$(document).ready(function() {

    // Activer DataTables
    var table = $('table').DataTable({
        paging: 0,
        searching: true,
        ordering: true,
        pageLength: 25,
        lengthChange: false
    });

    // Remplir la liste déroulante avec les noms des colonnes
    table.columns().every(function(index) {
        var columnName = $(table.column(index).header()).text();
        $('#columnFilterSelect').append(
            `<option value="${index}">${columnName}</option>`
        );
    });

    let selectedColumnIndex = null;

    // Changement de colonne à filtrer
    $('#columnFilterSelect').on('change', function() {
        selectedColumnIndex = $(this).val();
        $('#columnFilterInput').trigger('input');
    });

    // Recherche dans la colonne choisie
    $('#columnFilterInput').on('keyup change input', function() {
        if (selectedColumnIndex !== null && selectedColumnIndex !== "") {
            table.column(selectedColumnIndex).search(this.value).draw();
        }
    });

    // Bouton reset
    $('#resetSearch').on('click', function() {
        $('#columnFilterInput').val('');
        $('#columnFilterSelect').val('');
        table.search('').columns().search('').draw();
    });

});
