const tbody = document.querySelector("#catTable tbody");
const addRow = document.getElementById("addRow");
const saveCat = document.getElementById("saveCat");
const saveMsg = document.getElementById("saveMsg");
const deleteAll = document.getElementById("deleteAll");

const csvFile = document.getElementById("csvFile");
const uploadAppend = document.getElementById("uploadAppend");
const uploadReplace = document.getElementById("uploadReplace");

async function load(){
  const r = await fetch('/api/catalog');
  const items = await r.json();
  tbody.innerHTML = "";
  items.forEach(addRowFor);
}

function addRowFor(it){
  const tr = document.createElement("tr");
  tr.innerHTML = `<td contenteditable="true">${it.sku||''}</td>
                  <td contenteditable="true">${it.name||''}</td>
                  <td contenteditable="true">${it.price??0}</td>
                  <td contenteditable="true">${it.description||''}</td>`;
  tbody.appendChild(tr);
}

addRow.onclick = ()=> addRowFor({sku:"",name:"",price:0,description:""});

saveCat.onclick = async ()=>{
  const rows = [...tbody.querySelectorAll("tr")].map(tr=>{
    const tds = tr.querySelectorAll("td");
    return {sku: tds[0].textContent.trim(),
            name: tds[1].textContent.trim(),
            price: Number(tds[2].textContent.trim()||0),
            description: tds[3].textContent.trim()};
  }).filter(r => r.sku);
  const r = await fetch('/api/catalog', {method:'PUT', headers:{'Content-Type':'application/json'}, body: JSON.stringify(rows)});
  if (r.ok){ saveMsg.textContent = "Saved"; setTimeout(()=>saveMsg.textContent="",1200); load(); }
  else { saveMsg.textContent = "Error saving"; }
};

deleteAll.onclick = ()=>{
  showConfirmationDialog({
    title: "Delete All Catalog Items",
    message: "Are you sure you want to delete ALL catalog items?",
    details: "This will permanently remove every item from the catalog. This action cannot be undone.",
    confirmText: "Delete All Items",
    cancelText: "Cancel",
    onConfirm: deleteAllCatalogItems
  });
};

async function deleteAllCatalogItems() {
  const r = await fetch('/api/catalog', {method: 'DELETE'});
  if (r.ok){ load(); }
}

async function uploadCSV(mode){
  const file = csvFile.files[0];
  if (!file){ alert("Choose a CSV file first"); return; }
  const fd = new FormData();
  fd.append("file", file);
  const r = await fetch(`/api/catalog/upload?mode=${mode}`, {method:'POST', body: fd});
  const data = await r.json();
  if (!r.ok){ alert("Upload failed: " + (data.detail || JSON.stringify(data))); return; }
  load();
}

uploadAppend.onclick = ()=> uploadCSV("append");
uploadReplace.onclick = ()=> {
  if (!confirm("Replace entire catalog with CSV?")) return;
  uploadCSV("replace");
};

load();
