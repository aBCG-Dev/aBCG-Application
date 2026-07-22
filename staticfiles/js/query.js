
// variable that keeps all the filter information

var send_data = {}

$(document).ajaxStart(function(){
    $("body").addClass("loading"); 
    $('#loading').show();      
});

$(document).ajaxComplete(function(){
    $("body").removeClass("loading");
    $('#loading').hide();        
});


$(document).ready(function () {
    // reset all parameters on page load

    resetFilters();
    // bring all the data without any filters

    getAPIData();
    // get all countries from database via 

    // AJAX call into country select options

    getCategory();
    // get all varities from database via 

   

    // on selecting the country option

    getOption();



    $('#cat').on('change', function () {
        // since province and region is dependent 

        // on country select, emty all the options from select input

        // update the selected country

        if(this.value == "all")
            send_data['cat'] = "";
        else
            send_data['cat'] = this.value;

        getAPIData();
    });

    
    $('#option').on('change', function () {
        // get the api data of updated variety

        if(this.value == "all")
            send_data['option'] = "";
        else
            send_data['option'] = this.value;
        getAPIData();
    });

     $("#display_all").click(function(){
        resetFilters();
        getAPIData();
    })

  })  




/**
    Function that resets all the filters   
**/
function resetFilters() {
    $("#cat").val("all");
    $("#option").val("all");
  
    //clearing up the province and region select box

    getCategory("all");
    getOption("all");

    send_data['cat'] = '';
    send_data['option'] = '';
    send_data['format'] = 'json';
}

/**.
    Utility function to showcase the api data 
    we got from backend to the table content
**/


function getAPIData() {
    let url = $('#list_data').attr("url")
    $.ajax({
        method: 'GET',
        url: url,
        data: send_data,
        beforeSend: function(){
            $("#no_results h5").html("Loading data...");
        },
        success: function (result) {
            putTableData(result);
        },
        error: function (response) {
            $("#no_results h5").html("Something went wrong");
            $("#list_data").hide();
        }
    });
}

$("#next").click(function () {
    // load the next page data and 

    // put the result to the table body

    // by making ajax call to next available url

    let url = $(this).attr("url");
    if (!url)
        $(this).prop('all', true);

    $(this).prop('all', false);
    $.ajax({
        method: 'GET',
        url: url,
        success: function (result) {
            putTableData(result);
        },
        error: function(response){
            console.log(response)
        }
    });
})

$("#previous").click(function () {
    // load the previous page data and 

    // put the result to the table body 

    // by making ajax call to previous available url

    let url = $(this).attr("url");
    if (!url)
        $(this).prop('all', true);

    $(this).prop('all', false);
    $.ajax({
        method: 'GET',
        url: url,
        success: function (result) {
            putTableData(result);
        },
        error: function(response){
            console.log(response)
        }
    });
})

function getCategory() {
    // fill the options of countries by making ajax call

    // obtain the url from the countries select input attribute

    let url = $("#cat").attr("url");

    // makes request to getCountries(request) method in views

    $.ajax({
        method: 'GET',
        url: url,
        data: {},
        success: function (result) {

            cat_option = "<option value='all' selected>All Person Categories</option>";
            $.each(result["cat"], function (a, b) {
                 if(!b.includes("All")){
                    cat_option += "<option>" + b + "</option>"
                 }
            });
            $("#cat").html(cat_option)
        },
        error: function(response){
            console.log(response)
        }
    });
}


function getOption() {
    // fill the options of varities by making ajax call

    // obtain the url from the varities select input attribute

    let url = $("#option").attr("url");
    // makes request to getvariety(request) method in views

    $.ajax({
        method: 'GET',
        url: url,
        data: {},
        success: function (result) {
            search_options = "<option value='all' selected>All Search Types</option>";
            $.each(result["option"], function (a, b) {
                    search_options += "<option>" + b + "</option>"
            });
            $("#option").html(search_options)
        },
        error: function(response){
            console.log(response)
        }
    });
}
