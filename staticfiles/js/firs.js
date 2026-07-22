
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

function disableStatus(){
    $('#status').prop('disabled', true);
    $('#status').val("all");
//    window.status = "";
    send_data['status'] = "";
}

function enableStatus(){
    $('#status').prop('disabled', false);
}


$(document).ready(function () {
    // reset all parameters on page load
    resetFilters();
    // bring all the data without any filters
    send_data['cat'] = window.cat;
    send_data['status'] = window.status;
    //console.log(send_data);
    //console.log(window.status);
    if(window.cat == 'UIDB' || window.cat == 'MISSING'){
            enableStatus();
        }
        else{disableStatus();}
    getAPIData();

    getCategory();
  
    getPoliceStation();

    getGender();

    getFIRStatus();

    $('#cat').on('change', function () {
        if(this.value == 'UIDB' || this.value == 'MISSING'){
            enableStatus();
        }
        else{disableStatus();}
        if(this.value == "all"){
            send_data['cat'] = "";
            window.cat = "";
        }
        else{
            send_data['cat'] = this.value;
            window.cat = this.value;
        }
        $('#fir_no').autocomplete({
            source: window.auto_url + "?cat=" + window.cat + "&ps=" + window.user_ps + "&gender=" + window.gender + "&status=" + window.status
        });
        getAPIData();
    });

    $('#ps').on('change', function () {
       
        if(this.value == "all"){
            send_data['ps'] = "";
            window.user_ps = "";
        }
        else{
            send_data['ps'] = this.value;
            window.user_ps = this.value;
        }
        $('#fir_no').autocomplete({
            source: window.auto_url + "?cat=" + window.cat + "&ps=" + window.user_ps + "&gender=" + window.gender + "&status=" + window.status
        });
        getAPIData();
    });

    $('#gender').on('change', function () {
       
        if(this.value == "all"){
            send_data['gender'] = "";
            window.gender = "";
        }
        else{
            send_data['gender'] = this.value;
            window.gender = this.value;
        }
        $('#fir_no').autocomplete({
            source: window.auto_url + "?cat=" + window.cat + "&ps=" + window.user_ps + "&gender=" + window.gender + "&status=" + window.status
        });
        getAPIData();
    });

    $('#status').on('change', function () {
       
        if(this.value == "all"){
            send_data['status'] = "";
            window.status = "";
        }
        else{
            send_data['status'] = this.value;
            window.status = this.value;
        }
        $('#fir_no').autocomplete({
            source: window.auto_url + "?cat=" + window.cat + "&ps=" + window.user_ps + "&gender=" + window.gender + "&status=" + window.status
        });
        getAPIData();
    });

    $('#fir_no').change(function () {
        send_data['fir_no'] = this.value;
        getAPIData();
    });

    $('#fir_no_search_icon').on('click',function () {
        send_data['fir_no'] = $('#fir_no').val();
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
    $("#ps").val("all");
    $("#gender").val("all");
    $("#status").val("all");
    $("#fir_no").attr('placeholder', 'Enter FIR No');

    disableStatus();
    getCategory("all");
    getPoliceStation(user_ps);
    getGender("all");
    getFIRStatus("all")

    send_data['cat'] = '';
    send_data['ps'] = user_ps;
    send_data['gender'] = '';
    send_data['status'] = '';
    send_data['fir_no'] = '';
    send_data['format'] = 'json';
}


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
    let url = $("#cat").attr("url");

    $.ajax({
        method: 'GET',
        url: url,
        data: {},
        success: function (result) {

            cat_option = "<option value='all'>All Person Categories</option>";
            $.each(result["cat"], function (a, b) {
                if(!b.includes("All")){
                    if(b == send_data['cat']){
                        cat_option += "<option value='"+ b + "' selected>" + b + "</option>"
                    }
                    else{
                        cat_option += "<option value="+ b + ">" + b + "</option>"
                    }
                }
            });
            $("#cat").html(cat_option)
        },
        error: function(response){
            console.log(response)
        }
    });
}

function getPoliceStation() {
    let url = $("#ps").attr("url");

    $.ajax({
        method: 'GET',
        url: url,
        data: {},
        success: function (result) {
            ps_options = "<option value='all'>All Police Station</option>";
            $.each(result["ps"], function (a, b) {     
                if(b == user_ps){
                    ps_options += "<option selected>" + b + "</option>"
                }
                else{
                    ps_options += "<option>" + b + "</option>"
                }
                
            });
            $("#ps").html(ps_options)
        },
        error: function(response){
            console.log(response)
        }
    });
}

function getGender() {

    let url = $("#gender").attr("url");
    
    $.ajax({
        method: 'GET',
        url: url,
        data: {},
        success: function (result) {
            gender_options = "<option value='all' selected>All Gender</option>";
            $.each(result["gender"], function (a, b) {
                gender_options += "<option>" + b + "</option>"
            });
            $("#gender").html(gender_options)
        },
        error: function(response){
            console.log(response)
        }
    });
}

function getFIRStatus() {
   
    let url = $("#status").attr("url");
    
    $.ajax({
        method: 'GET',
        url: url,
        data: {},
        success: function (result) {
            status_options = "<option value='all'>All FIR Status</option>";
            $.each(result["status"], function (a, b) {
                var fir_status;
                if (b == 'Open'){fir_status = 'Untraced/ Unidentified';}
                else{fir_status = 'Traced/ Identified';}
                if(b == send_data['status']){
                    status_options += "<option value='" + b + "' selected>" + fir_status + "</option>"
                }
                else{
                    status_options += "<option value='" + b + "'>" + fir_status + "</option>"
                }
            });
            $("#status").html(status_options)
        },
        error: function(response){
            console.log(response)
        }
    });
}
