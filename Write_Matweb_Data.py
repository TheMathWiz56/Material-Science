import os
import time
import csv

root = r"C:\Users\amado\Documents\UTD Classes\Junior Year\Material Science\Scrapes"

class Write_Matweb_Data:
    def new_scrape(self):
        self.scrape_folder_name = "Scrape" + str(int(time.time()))
        folder_path = os.path.join(root, self.scrape_folder_name)
        os.mkdir(folder_path)
        self.folder_path = folder_path  # save it for later


    def new_page(self, page_num):
        filename = f"Page{page_num}.csv"
        filepath = os.path.join(self.folder_path, filename)

        # manually open file so it stays open
        self.csvfile = open(filepath, 'w', newline='')
        self.writer = csv.writer(self.csvfile)


    def add_material(self, row):
        # 'row' must be a list, e.g. ['Aluminum', '2700', '70e9']
        self.writer.writerow(row)


    def close_page(self):
        self.csvfile.close()