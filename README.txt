Custom_Hub 
============

Supported Versions:2.5.0.1627
State: RELEASED
PN: 41235-001 rev 3.0
Ref: TRAN-2646

The Custom Hub uses a custom protocol to fetch data from the DVR. It then uses the CustomJub_Config file to determine which translator to use for parsing the data by moving it to the corresponding input folder.


Additional Information
======================
CustomHub_config.xml is required in Command Media Archiver folder located in C:\Command Media Archive\Transactions\Process\dotNet\Input

Sample CustomHub_config.xml file

<?xml version="1.0" encoding="utf-8"?>
<configurations>
  <archiverConfigFolder>C:\Command Media Archive\</archiverConfigFolder>
  <configuration>
    <translatorInput>C:\Command Media Archive\Transactions\Process\Zebra_Banking.Central\Input</translatorInput>
    <siteId_terminalId_List>CustomHubXseries_84:24:8D:ED:A1:00 - 1</siteId_terminalId_List>  //"CustomHubXseries" is the siteId from the metafile, "84:24:8D:ED:A1:00 - 1" is the terminalId from data
  </configuration>
  <configuration>
    <translatorInput>C:\Command Media Archive\Transactions\Process\VaxtorLocalBanking.Central\Input</translatorInput>
    <siteId_terminalId_List>CustomHubXseries_VTestCamera</siteId_terminalId_List>
  </configuration>
  <configuration>
    <translatorInput>C:\Command Media Archive\Transactions\Process\VixVizion_Banking.Central\Input</translatorInput>
    <siteId_terminalId_List>CustomHubXseries_CRS6:Hall Camera</siteId_terminalId_List>
  </configuration>
  <configuration>
    <translatorInput>C:\Command Media Archive\Transactions\Process\O3_Sensor_Banking.Central\Input</translatorInput>
    <siteId_terminalId_List>CustomHubXseries_O3 Sensor</siteId_terminalId_List>
  </configuration>
</configurations>


