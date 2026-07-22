function loadImageDetails(){
  var img = document.getElementById("query-img-enlarged");
  document.getElementById("imageWidth").innerHTML = "Width: " + img.naturalWidth.toString();
  document.getElementById("imageHeight").innerHTML = "Height: " + img.naturalHeight.toString();
}

function loadFIRDetails(){
  window.location.href = 'details';
}

function ShowMessage(){
  window.alert('You are redirecting to an external website');
}